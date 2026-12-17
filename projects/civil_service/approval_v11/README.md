# V11 · прежний наклон, смещение вниз без поворота

**Исправлена ошибка V10: «опустить» — это сместить ниже, а не доворачивать козырёк к голове.** Видимая рабочая поверхность взята из V09, наклон возвращён; по вертикали она смещена на **2 мм вниз без вращения**. Соединение с фуражкой сохранено. Подгонялись только скрытый корень и локальное примыкание.

У бокового крепления исправлена обработка большого полигона стыка: она захватывала лишний участок боковины. Теперь граница разрезана до назначения материала, а нормали козырька не распространяются на соседние тканевые углы. Ремешок, петли, кнопки, задняя часть и общая форма тульи не переделывались. Новых полос, накладок или пластин нет.

[Полный пакет — Blender, SMD, исходники и сборщик](civil_service_peaked_v11_original_inclination.zip) — **Download raw file** · [Независимое сравнение наклона](INCLINATION_QA.json) · [Проверка соединения и сохранности остальных деталей](CHANGE_QA.json) · [Записанное замечание](USER_REMARKS.json) · [Подробности](README_RU.md).

## Сравнение профиля

V10 действительно получилась примерно на 3° круче. В V11 наклон снова совпадает с V09; отдельная проверка поверхности подтверждает только вертикальное смещение, без поворота.

| Исходный наклон V09 | Ошибочный наклон V10 | Исправленная V11 |
|---|---|---|
| ![V09](../approval_v09/visuals/male_gov_peaked_v09_side.jpg) | ![V10](../approval_v10/visuals/male_gov_peaked_v10_side.jpg) | ![V11](visuals/male_gov_peaked_v11_side.jpg) |

| Контрольный профиль | V09 | V10 | V11 |
|---|---:|---:|---:|
| Мужской | 54.23° | 57.28° | 54.23° |
| Женский | 50.81° | 54.27° | 50.81° |

Это контрольный угол, вычисленный по одинаковым точкам изогнутого центрального профиля, а не утверждение, что весь козырёк плоский.

## Государственные

### Мужская

| Спереди | Три четверти | Сбоку | Сзади |
|---|---|---|---|
| ![front](visuals/male_gov_peaked_v11_front.jpg) | ![threequarter](visuals/male_gov_peaked_v11_threequarter.jpg) | ![side](visuals/male_gov_peaked_v11_side.jpg) | ![rear](visuals/male_gov_peaked_v11_rear.jpg) |

**Примыкание и боковые крепления крупно:**

| Слева | Справа |
|---|---|
| ![joint_left](visuals/male_gov_peaked_v11_joint_left.jpg) | ![joint_right](visuals/male_gov_peaked_v11_joint_right.jpg) |

### Женская

| Спереди | Три четверти | Сбоку | Сзади |
|---|---|---|---|
| ![front](visuals/female_gov_peaked_v11_front.jpg) | ![threequarter](visuals/female_gov_peaked_v11_threequarter.jpg) | ![side](visuals/female_gov_peaked_v11_side.jpg) | ![rear](visuals/female_gov_peaked_v11_rear.jpg) |

**Примыкание и боковые крепления крупно:**

| Слева | Справа |
|---|---|
| ![joint_left](visuals/female_gov_peaked_v11_joint_left.jpg) | ![joint_right](visuals/female_gov_peaked_v11_joint_right.jpg) |

## Партийные

### Мужская

| Спереди | Три четверти | Сбоку | Сзади |
|---|---|---|---|
| ![front](visuals/male_party_peaked_v11_front.jpg) | ![threequarter](visuals/male_party_peaked_v11_threequarter.jpg) | ![side](visuals/male_party_peaked_v11_side.jpg) | ![rear](visuals/male_party_peaked_v11_rear.jpg) |

**Примыкание и боковые крепления крупно:**

| Слева | Справа |
|---|---|
| ![joint_left](visuals/male_party_peaked_v11_joint_left.jpg) | ![joint_right](visuals/male_party_peaked_v11_joint_right.jpg) |

![Спереди крупно](visuals/male_party_peaked_v11_badge_detail.jpg)

### Женская

| Спереди | Три четверти | Сбоку | Сзади |
|---|---|---|---|
| ![front](visuals/female_party_peaked_v11_front.jpg) | ![threequarter](visuals/female_party_peaked_v11_threequarter.jpg) | ![side](visuals/female_party_peaked_v11_side.jpg) | ![rear](visuals/female_party_peaked_v11_rear.jpg) |

**Примыкание и боковые крепления крупно:**

| Слева | Справа |
|---|---|
| ![joint_left](visuals/female_party_peaked_v11_joint_left.jpg) | ![joint_right](visuals/female_party_peaked_v11_joint_right.jpg) |

![Спереди крупно](visuals/female_party_peaked_v11_badge_detail.jpg)

Чёрный партийный цвет и точная мини-эмблема сохранены. Кепки C, береты, одежда, транспорт и кобуры не изменялись. StudioMDL/игра/анимации не тестировались. Пользователь эту правку ещё не принимал.
