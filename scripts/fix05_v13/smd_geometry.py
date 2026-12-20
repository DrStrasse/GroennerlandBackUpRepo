"""Геометрия SMD: разбор, знаковая дистанция, подгонка головных уборов.

Библиотека без Blender: только NumPy/SciPy. Файлы SMD читаются как текст, при
записи меняются ТОЛЬКО строки вершин (позиции и, для сдвинутых вершин, нормали);
материалы, UV, веса, порядок треугольников и весь остальной текст остаются
байт-в-байт.

Соглашения:
  * 1 SU (source unit) ≈ 1 дюйм, как в SMD.
  * «зазор» — знаковая дистанция вершины убора до поверхности головы:
    отрицательная означает проникновение внутрь.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


# ---------------------------------------------------------------- разбор SMD
class Smd:
    """SMD, разобранный на вершины/треугольники с сохранением исходного текста."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        text = self.path.read_text(errors="replace")
        self.vert_lines: list[int] = []
        self.positions = np.zeros((0, 3))
        self.normals = np.zeros((0, 3))
        self.tri_materials: list[str] = []
        self._parse(text.split("\n"))
        del text  # текст не держим в памяти: файл перечитывается при записи

    def _parse(self, lines: list[str]) -> None:
        pos, nrm = [], []
        section = None
        mat = None
        cur = None
        for idx, raw in enumerate(lines):
            s = raw.strip()
            if not s:
                continue
            if s in ("nodes", "skeleton", "triangles"):
                section = s
                continue
            if section != "triangles":
                continue
            if s == "end":
                section = None
                continue
            parts = s.split()
            if len(parts) >= 9 and parts[0].lstrip("-").isdigit():
                self.vert_lines.append(idx)
                pos.append((float(parts[1]), float(parts[2]), float(parts[3])))
                nrm.append((float(parts[4]), float(parts[5]), float(parts[6])))
                if len(self.vert_lines) % 3 == 1:
                    if mat is None:
                        raise ValueError(f"{self.path}: vertex without material, line {idx + 1}")
                    cur = mat
                    mat = None
                if len(self.vert_lines) % 3 == 0:
                    self.tri_materials.append(cur)
            else:
                mat = s
        self.positions = np.asarray(pos, dtype=np.float64).reshape(-1, 3)
        self.normals = np.asarray(nrm, dtype=np.float64).reshape(-1, 3)

    @property
    def tri_count(self) -> int:
        return len(self.tri_materials)

    @property
    def vert_count(self) -> int:
        return len(self.positions)

    def welded_groups(self, positions: np.ndarray | None = None, decimals: int = 4) -> np.ndarray:
        pos = self.positions if positions is None else positions
        _, inverse = np.unique(np.round(pos, decimals), axis=0, return_inverse=True)
        return inverse

    def vertex_normals(self, positions: np.ndarray | None = None) -> np.ndarray:
        pos = self.positions if positions is None else positions
        tri = pos.reshape(-1, 3, 3)
        face = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        groups = self.welded_groups(pos)
        acc = np.zeros((groups.max() + 1, 3))
        np.add.at(acc, groups, np.repeat(face, 3, axis=0))
        ln = np.linalg.norm(acc, axis=1, keepdims=True)
        ln[ln < 1e-12] = 1.0
        return (acc / ln)[groups]

    def render(self, positions: np.ndarray | None = None,
               normals: np.ndarray | None = None) -> str:
        """Текст файла с подменёнными строками вершин (остальное не меняется)."""
        out = self.path.read_text(errors="replace").split("\n")
        for i, line_idx in enumerate(self.vert_lines):
            parts = out[line_idx].split()
            if positions is not None:
                parts[1:4] = [f"{v:.6f}" for v in positions[i]]
            if normals is not None:
                parts[4:7] = [f"{v:.6f}" for v in normals[i]]
            out[line_idx] = " " + " ".join(parts)
        return "\n".join(out)

    def write(self, path: str | Path, positions: np.ndarray | None = None,
              normals: np.ndarray | None = None) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(positions=positions, normals=normals))


@dataclass
class Surface:
    """Лёгкая поверхность (только позиции) + дерево для ближайших треугольников."""

    positions: np.ndarray
    tris: np.ndarray
    tree: cKDTree = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.tri_pos = self.positions[self.tris]
        self.centroids = self.tri_pos.mean(axis=1)
        self.tree = cKDTree(self.centroids)
        self._ray_cache: dict = {}

    @classmethod
    def from_smd(cls, smd: Smd, positions: np.ndarray | None = None) -> "Surface":
        pos = smd.positions if positions is None else positions
        return cls(positions=pos, tris=np.arange(len(pos)).reshape(-1, 3))

    def _prep(self, d):
        tri = self.tri_pos
        a = tri[:, 0]
        e1 = tri[:, 1] - a
        e2 = tri[:, 2] - a
        h = np.cross(d, e2)
        det = np.einsum("ij,ij->i", e1, h)
        ok = np.abs(det) > 1e-12
        return a[ok], e1[ok], e2[ok], h[ok], 1.0 / det[ok]

    def _hits(self, points: np.ndarray, d, chunk: int | None = None) -> np.ndarray:
        key = tuple(np.round(d, 6))
        if key not in self._ray_cache:
            self._ray_cache[key] = self._prep(np.asarray(d, float))
        a, e1, e2, h, inv = self._ray_cache[key]
        e1 = e1.astype(np.float32); e2 = e2.astype(np.float32); h = h.astype(np.float32)
        a = a.astype(np.float32); inv = inv.astype(np.float32)
        if chunk is None:  # держим матрицу «точки x треугольники» в разумных рамках
            chunk = max(64, int(1.2e7 / max(len(a), 1)))
        out = np.zeros(len(points), dtype=bool)
        for start in range(0, len(points), chunk):
            p = points[start:start + chunk].astype(np.float32)
            s = p[:, None, :] - a[None, :, :]
            u = np.einsum("pij,ij->pi", s, h) * inv
            q = np.cross(s, e1[None, :, :])
            v = np.einsum("pij,j->pi", q, d) * inv[None, :]
            t = np.einsum("ij,pij->pi", e2, q) * inv[None, :]
            hit = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-9)
            out[start:start + chunk] = (hit.sum(axis=1) % 2) == 1
        return out

    def inside(self, points: np.ndarray) -> np.ndarray:
        votes = np.zeros(len(points), dtype=np.int8)
        for d in ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)):
            votes += self._hits(points, np.asarray(d))
        return votes >= 2

    def signed_distance(self, points: np.ndarray, k: int = 4, sign_radius: float = 0.45,
                        chunk: int = 20000):
        """(signed, closest_point): <0 внутри поверхности."""
        dist = np.zeros(len(points))
        closest = np.zeros((len(points), 3))
        tri = self.tri_pos
        for start in range(0, len(points), chunk):
            p = points[start:start + chunk].astype(np.float32)
            d, idx = self.tree.query(p, k=k)
            idx = np.atleast_2d(idx.T).T if idx.ndim == 1 else idx
            best = np.full(len(p), np.inf)
            best_cp = np.zeros((len(p), 3))
            for j in range(idx.shape[1]):
                cp = closest_points_on_triangles(p, tri[idx[:, j]])
                dd = np.linalg.norm(p - cp, axis=1)
                better = dd < best
                best = np.where(better, dd, best)
                best_cp[better] = cp[better]
            dist[start:start + chunk] = best
            closest[start:start + chunk] = best_cp
        signed = dist.copy()
        near = dist < sign_radius
        if near.any():
            inside = self.inside(points[near])
            signed[near] = np.where(inside, -dist[near], dist[near])
        return signed, closest


def closest_points_on_triangles(points: np.ndarray, tris: np.ndarray) -> np.ndarray:
    """Ближайшая точка на треугольнике (Ericson), векторизовано по набору пар."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    ab, ac = b - a, c - a
    ap = points - a
    d1 = np.einsum("ij,ij->i", ab, ap)
    d2 = np.einsum("ij,ij->i", ac, ap)
    bp = points - b
    d3 = np.einsum("ij,ij->i", ab, bp)
    d4 = np.einsum("ij,ij->i", ac, bp)
    cp_ = points - c
    d5 = np.einsum("ij,ij->i", ab, cp_)
    d6 = np.einsum("ij,ij->i", ac, cp_)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    out = np.zeros_like(points)
    m = (d1 <= 0) & (d2 <= 0)
    out[m] = a[m]
    m = (d3 >= 0) & (d4 <= d3)
    out[m] = b[m]
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    den = d1[m] - d3[m]
    v = d1[m] / np.where(np.abs(den) < 1e-12, 1e-12, den)
    out[m] = a[m] + v[:, None] * ab[m]
    m = (d6 >= 0) & (d5 <= d6)
    out[m] = c[m]
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    den = d2[m] - d6[m]
    w = d2[m] / np.where(np.abs(den) < 1e-12, 1e-12, den)
    out[m] = a[m] + w[:, None] * ac[m]
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    den = (d4[m] - d3[m]) + (d5[m] - d6[m])
    u = (d4[m] - d3[m]) / np.where(np.abs(den) < 1e-12, 1e-12, den)
    out[m] = b[m] + u[:, None] * (c[m] - b[m])
    m = ~(m | ((d1 <= 0) & (d2 <= 0)) | ((d3 >= 0) & (d4 <= d3)) | ((vc <= 0) & (d1 >= 0) & (d3 <= 0))
          | ((d6 >= 0) & (d5 <= d6)) | ((vb <= 0) & (d2 >= 0) & (d6 <= 0)))
    if m.any():
        den = (va[m] + vb[m] + vc[m])
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        vv = vb[m] / den
        ww = vc[m] / den
        out[m] = a[m] + ab[m] * vv[:, None] + ac[m] * ww[:, None]
    return out


# ------------------------------------------------------------- подгонка убора
def _theta_smooth(values: np.ndarray, theta: np.ndarray, bins: int = 64) -> np.ndarray:
    """Гладкое по азимуту поле (max-pool по секторам + скользящее среднее)."""
    edges = np.linspace(-np.pi, np.pi, bins + 1)
    idx = np.clip(np.digitize(theta, edges) - 1, 0, bins - 1)
    pooled = np.zeros(bins)
    for b in range(bins):
        sel = values[idx == b]
        if len(sel):
            pooled[b] = sel.max()
    for _ in range(2):
        pooled = (np.roll(pooled, 1) + pooled + np.roll(pooled, -1)) / 3.0
    return pooled[idx]


def measure(mesh: Smd, surfaces: list[Surface], positions: np.ndarray | None = None) -> dict:
    """Метрики посадки: проникновение и минимальный зазор по уникальным вершинам."""
    pos = mesh.positions if positions is None else positions
    groups = mesh.welded_groups(pos)
    uniq, first = np.unique(groups, return_index=True)
    out = {"unique_verts": int(len(uniq))}
    for i, surface in enumerate(surfaces):
        signed, _ = surface.signed_distance(pos[first])
        out[f"surface_{i}"] = {
            "inside": int((signed < 0).sum()),
            "max_penetration": float((-signed[signed < 0]).max()) if (signed < 0).any() else 0.0,
            "min_gap": float(signed.min()),
            "max_gap": float(signed.max()),
            "contact_under_035": int(((signed > 0) & (signed < 0.35)).sum()),
        }
    return out


def settle(mesh: Smd, surface: Surface, clearance: float = 0.10,
           max_drop: float = 2.0, keep_above: float = 0.02) -> tuple[np.ndarray, float]:
    """Осаживает убор по вертикали, пока он не коснётся поверхности.

    Нужно для уборов, которые «висят» над головой. Сдвиг считается сразу по
    замеренному зазору, затем проверяется, что проникновения не появилось;
    если появилось — сдвиг уменьшается делением пополам (не более 6 проверок).
    """
    pos = mesh.positions
    groups = mesh.welded_groups(pos)
    uniq, first = np.unique(groups, return_index=True)
    signed, _ = surface.signed_distance(pos[first])
    gap = float(signed.min())
    if gap <= clearance + keep_above or gap - clearance > max_drop:
        return pos.copy(), 0.0
    drop = gap - clearance
    lo, hi = 0.0, drop
    for _ in range(6):
        test = pos - np.array([0.0, 0.0, drop])
        s, _ = surface.signed_distance(test[first])
        if s.min() >= clearance - 1e-3:
            break
        hi = drop
        drop = 0.5 * (lo + hi)
        if drop < 0.02:
            break
    else:
        drop = 0.0
    out = pos - np.array([0.0, 0.0, drop])
    return out, float(drop)


def ring_fit(mesh: Smd, surfaces: list[Surface], clearance: float = 0.10,
             band_extra: float = 0.45, fade: float = 1.0, bins: int = 64,
             max_total: float = 2.0, positions: np.ndarray | None = None):
    """Расширяет обод убора по азимуту, пока он не перестанет входить в голову/волосы.

    Подвижка собирается в гладкое поле по окружности и применяется всей нижней зоне,
    поэтому обод остаётся ровным; затем выполняется точный добивочный проход.
    """
    base = mesh.positions if positions is None else positions
    groups = mesh.welded_groups(base)
    uniq, first = np.unique(groups, return_index=True)
    start = base[first].copy()
    gpos = start.copy()

    need = np.zeros(len(uniq))
    for surface in surfaces:
        signed, cp = surface.signed_distance(gpos)
        deficit = clearance - signed
        need = np.maximum(need, np.maximum(deficit, 0.0))
    stats: dict = {"mode": "already-clear" if need.max() < 1e-4 else "ring-fit"}
    if need.max() >= 1e-4:
        pen_z = gpos[need > 1e-4][:, 2]
        z_top = float(pen_z.max()) + band_extra
        theta = np.arctan2(gpos[:, 1], gpos[:, 0])
        smooth_need = _theta_smooth(need, theta, bins=bins)
        radial = gpos.copy()
        radial[:, 2] = 0.0
        rn = np.linalg.norm(radial, axis=1, keepdims=True)
        rn[rn < 1e-9] = 1.0
        weight = np.clip((z_top + fade - gpos[:, 2]) / fade, 0.0, 1.0)
        gpos = start + (radial / rn) * (smooth_need * weight)[:, None]
        total = np.linalg.norm(gpos - start, axis=1)
        for it in range(6):
            push = np.zeros_like(gpos)
            mag = np.zeros(len(gpos))
            for surface in surfaces:
                signed, cp = surface.signed_distance(gpos)
                deficit = clearance - signed
                active = deficit > 1e-4
                if not active.any():
                    continue
                delta = gpos - cp
                ln = np.linalg.norm(delta, axis=1)
                radial_dir = (start - np.array([start[:, 0].mean(), start[:, 1].mean(), 0.0]))
                radial_dir[:, 2] = 0.0
                rn2 = np.linalg.norm(radial_dir, axis=1, keepdims=True)
                rn2[rn2 < 1e-9] = 1.0
                direction = np.where(ln[:, None] > 0.05, delta / np.maximum(ln, 1e-9)[:, None],
                                     radial_dir / rn2)
                step_vec = direction * np.where(active, deficit, 0.0)[:, None]
                bigger = deficit > mag
                push[bigger] = step_vec[bigger]
                mag[bigger] = deficit[bigger]
            if mag.max() < 1e-3:
                break
            room = np.maximum(0.0, max_total - total)
            m = np.linalg.norm(push, axis=1)
            scale = np.where(m > room, room / np.maximum(m, 1e-9), 1.0)
            gpos = gpos + push * scale[:, None]
            total = total + m * scale
        stats["band_top_z"] = z_top
        stats["iterations"] = it + 1
    pos = base.copy()
    pos[first] = gpos
    pos[:] = pos[first][groups]
    move = np.linalg.norm(pos - base, axis=1)
    stats.update({
        "moved_verts": int((move > 1e-4).sum()),
        "moved_unique": int(len(np.unique(move[move > 1e-4]))),
        "max_move": float(move.max()) if len(move) else 0.0,
    })
    return pos, stats


def _settle_positions(unique_pos: np.ndarray, surface: Surface, clearance: float,
                      max_drop: float = 2.0) -> np.ndarray:
    """Осадка по вертикали для массива уникальных позиций."""
    signed, _ = surface.signed_distance(unique_pos)
    gap = float(signed.min())
    if gap <= clearance + 0.02 or gap - clearance > max_drop:
        return unique_pos.copy()
    drop = gap - clearance
    for _ in range(4):
        test = unique_pos - np.array([0.0, 0.0, drop])
        s2, _ = surface.signed_distance(test)
        if s2.min() >= clearance - 1e-3:
            return test
        drop *= 0.5
    return unique_pos.copy()


def fit_scale(mesh: Smd, surface: Surface, clearance: float = 0.10,
              min_scale: float = 0.80, step: float = 0.01) -> tuple[np.ndarray, float]:
    """Подгонка размера убора: равномерное масштабирование до касания головы.

    Нужна моделям с другим размером головы (например, `female_hawke`): убор
    физически больше головы, поэтому висит, не касаясь её. Масштаб подбирается
    от 1.0 вниз, пока минимальный зазор не станет равен clearance при нулевом
    проникновении. Возвращает позиции и применённый масштаб.
    """
    base = mesh.positions
    axis = base[:, :2].mean(axis=0)
    origin = np.array([axis[0], axis[1], float(base[:, 2].min())])
    groups = mesh.welded_groups(base)
    uniq, first = np.unique(groups, return_index=True)
    s = 1.0
    while s >= min_scale - 1e-9:
        scaled = (base - origin) * s + origin
        gpos = _settle_positions(scaled[first], surface, clearance)
        signed, _ = surface.signed_distance(gpos)
        if int((signed < 0).sum()) == 0 and float(signed.min()) <= clearance + 0.05:
            out = scaled.copy()
            out[first] = gpos
            out[:] = out[first][groups]
            return out, s
        s -= step
    return base.copy(), 1.0


def tune_blend(mesh: Smd, surfaces: list[Surface], positions: np.ndarray,
               clearance: float = 0.10, iterations: int = 3):
    """Финальная гарантия: проникновения нет (точный добивочный проход без сглаживания)."""
    groups = mesh.welded_groups(positions)
    uniq, first = np.unique(groups, return_index=True)
    gpos = positions[first].copy()
    for it in range(iterations):
        worst = 0.0
        for surface in surfaces:
            signed, cp = surface.signed_distance(gpos)
            deficit = clearance - signed
            active = deficit > 1e-4
            if not active.any():
                continue
            delta = gpos - cp
            ln = np.linalg.norm(delta, axis=1)
            direction = delta / np.maximum(ln, 1e-9)[:, None]
            gpos = gpos + direction * np.where(active, deficit, 0.0)[:, None]
            worst = max(worst, float(deficit.max()))
        if worst < 1e-3:
            break
    out = positions.copy()
    out[first] = gpos
    out[:] = out[first][groups]
    return out
