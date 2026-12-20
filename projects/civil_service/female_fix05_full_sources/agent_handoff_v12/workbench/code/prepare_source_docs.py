from pathlib import Path
import json,shutil,subprocess,sys
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate'
def put(p,s):
 if p.exists():p.unlink()
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
readme='''# FIX05 — полный комплект женских ИСХОДНИКОВ / кандидат, НЕ финальная сборка

**11 героинь × 6 ведомств = 66 самостоятельных QC. Это полные SMD/QC/VMT/VTF и сопутствующие исходники, не патч поверх FIX04 и не скомпилированный аддон.**

## Важный незакрытый этап
Анимационная приёмка погон НЕ пройдена: источник-диагностика на female_01 выявила пересечения новых погон с кителем при подъёме/выносе рук. Некоторые пересечения обнаружены и в нейтральном положении; число пересечённых рёбер не равно числу видимых дефектов. См. `qa_reports/fix05/RANK_REPRESENTATIVE_MOTION_AUDIT.json`. Поэтому этот архив **нельзя выдавать за завершённый релиз FIX05**. StudioMDL и GMod не запускались; старый лимит 32 материалов превышен, найдено до 48 используемых слотов. Пригодность конкретного целевого компилятора НЕ подтверждена.

## Что действительно установлено в исходники
- 55 непартийных Collar оставлены единственным blank0; файлы значков и их вызовы удалены. Стойка кителя, Ribbons, лица, кисти и брюки 2/3 сохранены.
- 55 Epaulettes: 0–16 → `project_f_rank_00…16.smd`, 17 → none, 18 → исходный одобренный чистый погон. Всего 935 файлов, 17 разных геометрий у каждой модели/ведомства. В 11 Party — только blank. Параллельная группа званий не добавлена.
- Настоящие доноры FIX02 и Army V35. У №09–12 отдельно задокументировано восстановление сильно упрощённых звёзд из **подлинной звезды №07 того же семейства проекта**: доска/плетение/крепёж, число и расположение звёзд исходных №09–12 сохранены; это не точная побайтовая копия доноров. Не придуманы новые звания, рисунок не зеркалился.
- Индивидуальная посадка головных уборов, сохранение толщины слоёв кепки, отдельные реальные сжатые причёски Hair4/5/6 у семи героинь; исходные Hair0–3 и встроенные волосы в головах не вырезаны. Жёсткий родной Head1 вес1 у уборов. Rochelle: наклон вокруг передней опоры вместо прорези под хвост. Female04: локальное освобождение передне-левой кромки берета под Headset3, не подъём всего убора.
- Талийные ремни подогнаны отдельно по действительной поверхности FG-семейства и Party. Сохранены оригинальные пряжка/щиток/ромб как единая геометрия, а не перепроецированы на ткань. Перепривязка самого ремня к кителю и локальный запас проверены в пяти источник-позах.
- Чтобы после сужения ремня не оставлять кобуру висящей в воздухе, у **самого ремня** добавлен маленький кожаный переходник из 12 треугольников. Получилось 3892 вместо 3880 треугольников; новые UV используют существующую палитру ремня. Геометрия, веса, материалы, файлы кобур владельца A/B/C НЕ изменены. Группы и состояния кобур тоже не заменены.
- Индивидуальные матовые материалы ног для обеих юбок у всех 11 героинь, одинаковый тон при обеих парах обуви. Геометрия, UV, веса, подол, материалы обуви/юбки/лица не перекрашены.

## Совместимость и сборка
`FIX05_HAIR_HAT_COMPATIBILITY.json` — рекомендуемые пары; `FIX05_PRESETS.json` — реальные новые числовые body; `FIX05_BODY_MIGRATION.json` — порядок, множители и соответствие старых состояний. **Старые сохранённые числовые body несовместимы.** Имена новых моделей: `gr/uniform_fix05/{department}/{female_id}.mdl`, FIX04 не перезаписывается.

Проверка файлов офлайн: `python verify_sources.py`.
Сначала только список команд: `python compile_all.py`.
Запуск своего StudioMDL (здесь НЕ выполнялся):
`python compile_all.py --studiomdl "PATH/TO/studiomdl.exe" --game "PATH/TO/garrysmod" --run`
Для копирования материалов предусмотрен отдельный `--install-materials`; скрипт не перезаписывает отличающиеся материалы без явного `--overwrite-materials`.

Исторические проверки FIX02/FIX04 оставлены как история. Текущие отчёты — `qa_reports/fix05`, текущие листы — `review/fix05`. Полные источник-позы не заменяют игровой тест; отдельные старшие плетёные знаки на общих миниатюрах малы, проверяйте SMD и крупные виды. Весь комплект передаётся честно как **полный исходный кандидат с указанными незакрытыми проверками**, а не готовая игровая сборка.
'''
limitations='''# FIX05 — незакрытые ограничения и условия передачи

1. **Погоны: источник-проверка движения не пройдена.** На female_01/FG и Army есть рёбра погон, пересекающие действительную деформированную поверхность кителя при выносе и подъёме рук; отдельные пересечения есть в rest/crouch. Это открытая задача, не PASS. Проверены репрезентативные 00/09/16, а не все анимации 935 файлов. Нельзя объявлять весь FIX05 завершённым по статичным листам и различающимся хешам.
2. **StudioMDL / Garry's Mod не запускались.** Нет настоящего журнала компилятора и кадров из игры. В текущем каталоге до 48 используемых материалов, все 66 моделей выше старого предела32. Подходящая ветка компилятора и её лимиты не проверены.
3. Восстановление звёзд 09–12 использует настоящий более детальный знак №07 соответствующего семейства, с исходными количеством/положениями и фактическим цветовым UV09–12. Подробная цепочка происхождения и все изменения есть в отчёте. Это явно раскрытая реставрация, а не заявление о неизменности всех донорских вершин. Знак16 наследует приближённую реконструкцию из самого проекта V35/таблицы V08; точное соответствие недоступному авторскому рисунку не заявляется.
4. Тесты голов, волос, гарнитур и очков — источник-геометрия/Blender. Все игровые анимации и произвольные старые Hair×headwear не приняты. Используйте рекомендованные пары, а не любую сохранённую старую причёску с любым убором. Матрица Head1-поз не является нативным тестом физики длинных волос.
5. Ремень изменён с разрешения владельца: посадка/веса самого ремня, сохранение родного рельефа пряжки, 12-треугольный ременной переходник к неподвижным исходным A/B/C. Кобуры не сдвигались и не редактировались. Диагностические ограничения пяти поз не доказывают отсутствие пересечений во всех анимациях игры.
6. Повязки FIX03–04 сохранены без изменений и отдельно показаны в контрольных источник-позах. Унаследованные ограничения пропорций/деформации символов при предельном подъёме руки НЕ исправлялись. В Army группа повязки остаётся blank-only, не появляется доступная повязка; унаследованный неиспользуемый SMD может оставаться как исходник, но не вызывается QC.
7. Сохранены пять известных внешних глазных VTF: `models/humans/male/eyeball_r`, `models/humans/male/pupil_r`, `models/characters/security_suit_fem/shared/eyeball_base`, `models/characters/security_suit_fem/hawke/hawke_iris`, `models/lt_c/sci_fi/humans/l4d/eye-iris-weyland`. `engine/eye-cornea` — ресурс движка. Белые/упрощённые глаза в Blender не являются изменением лиц или доказательством нативной исправности.
8. Библиотеки полноценных игровых анимаций не поставляются. Родные доступные skeleton/flex/VTA/physics/reference idle сохранены. Старые числовые body несовместимы с новой матрицей; используйте новые пресеты и таблицу миграции.
'''
for name,text in [('README.md',readme),('KNOWN_LIMITATIONS.md',limitations)]:put(K/name,text);(P/name).write_text(text)
mods=json.loads((K/'MODELS.json').read_text());native={'StudioMDL':'NOT_RUN','GMod':'NOT_RUN','target_compiler_material_limit':'UNPASSED_MAX48_ABOVE_OLD32','rank_motion_source_diagnostic':'FAILED_REQUIRES_FURTHER_WORK','archive_kind':'FULL_EDITABLE_SOURCE_CANDIDATE_NOT_FINAL_RELEASE','FIX04_immutable':True,'men_assets_modified':False};put(K/'NATIVE_ACCEPTANCE.json',json.dumps(native,indent=2));(P/'NATIVE_ACCEPTANCE.json').write_text(json.dumps(native,indent=2))
lines=['# FIX05 — 66 независимых QC / текущий индекс','', '**Полный исходный кандидат, не финальная игровая сборка.**','']
for m in mods:
 lines.append(f"- {m['model']} / {m['department']}: `{m['qc']}` → `{m['mdl']}`; {m['raw_independent_combinations']} независимых комбинаций.")
put(K/'INDEX.md','\n'.join(lines)+'\n')
# Never overwrite the original hardlinked dry-run in place.
out=subprocess.check_output([sys.executable,str(K/'compile_all.py')],text=True);assert out.count(' -nop4 ')==66;put(K/'COMPILE_DRY_RUN.txt',out)
# Copy only local builders/auditors, no SSH restoration scripts or authentication files.
selected=['build_ranks_full.py','build_ranks_v2.py','restore_project_star_detail.py','refine_rank_star_clearance.py','fit_heads_monotonic.py','repair_head_final_normals.py','finish_04_headset_clearance.py','fit_waist_belts.py','fit_waist_final.py','optimize_waist_pose_clearance.py','restore_belt_hardware.py','attach_belt_mount.py','diagnostic_poses.py','preflight_full_sources.py','audit_rank_motion.py','check_holster_attachment.py','audit_waist_fit.py','render_heads.py','render_rank_grids.py','render_full_poses.py','render_legs_same_light.py']
for name in selected:
 dst=K/'tools/fix05'/name;dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():dst.unlink()
 shutil.copy2(P/name,dst)
put(K/'tools/fix05/REBUILD_NOTES.md','These are the exact workbench builders/auditors. Their original transient layout /var/tmp/gr_female_fix05 and sibling project helpers is explicit in the code; they are not claimed to be a one-click portable regenerator. All final QC/SMD/material inputs needed by compile_all.py are already included in this standalone archive. Original male rank donors are provenance inputs only and no male characters are included. See RANK_STAR_DETAIL_RESTORATION.json and source SHA records.\n')
print('SOURCE_DOCS_PREPARED',len(mods),flush=True)
