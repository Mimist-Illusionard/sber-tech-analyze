# TASK-PR2-PE — валидация ProductExit v1.1

Дата: 2026-12-10. Рабочая модель опубликована через jArchi/ACLI. Применимые проверки изменений пройдены; общий исторический evidence-lint сохраняет замечания. GUI-жест и испытания продукта не заявляются выполненными.

| Проверка | Статус | Основание |
|---|---|---|
| Baseline и резервная копия | PASS | Снимок текущей модели после CT, content-addressed backup; исходный source.archimate не изменён |
| Исходные объекты и виды | PASS | 841 элемент и 889 отношений не изменены; все 150 прежних видов сохранены |
| ChangeTwin | PASS | Все свойства, фигуры и связи CT view семантически идентичны checkpoint |
| Ровно один PE view / один EA-00 | PASS | Один новый native ArchimateDiagramModel; в EA-00 ровно одна новая ссылка, прежние фигуры и свойства сохранены |
| Навигация | PASS | 174 native View References; достижимы 151/151 вида, включая 150 прежних; глубина ≤2 |
| GUI-переход двойным щелчком | NOT RUN | Сохраняется указание пользователя работать через jArchi/ACLI без управления ПК; граф ссылок проверен отдельно |
| optimize_demo.py | PASS | Эталон совпал: 5 млн ₽/год, NPV 6,416126 млн; неизвестная зависимость и запреты обработаны |
| calendar_demo.py | PASS | Эталон совпал: лучший из перечисленных месяц 10, NPV 9,347112 млн; месяц 11 −6,033593 млн; отказ при запрете, unknown и бюджете |
| validate_package.py --model checkpoint | PASS | 26 требований; 6 BR; 7 C/F; 4 механизма; 17 сравнений; 35 источников; 14 UUID/type/name/ID/status |
| Отличие от старого baseline комплекта | EXPECTED | SHA не совпадает с доснимком до CT; используется актуальный checkpoint после CT, все 14 UUID совпали |
| view-contract.json | PASS | Все обязательные требования, 7 C/F, 3 сервиса и 4 механизма видимы; все 7 обязательных конкурентов в notes |
| Системные требования | PASS | 26 native Requirement: 16 FR, 8 NFR, 2 IR; 18 Must / 7 Should / 1 Could; баллы пересчитаны, тексты и приёмка сохранены |
| Доказательность | PASS | 87 новых элементов P/TO-BE; отношения P/H; все source_id/claim_id разрешаются; старые источники/утверждения сохранены |
| XML, UUID, endpoints, сохранность | PASS | Структурный валидатор пройден; новых проблем 0 |
| Унаследованный evidence-lint | FAIL (унаследовано) | 21 INVALID_EVIDENCE_STATUS и 284 MISSING_EVIDENCE_PROPERTIES; тот же набор был до PE, автоматически не исправлен |
| Метамодель установленной Archi | PASS | 1096/1096 отношений разрешены; отклонений 0; подмен типов нет |
| Загрузка / сохранение / повторная загрузка | PASS | Native Archi 5.10.0.202608252016 / jArchi 1.12.0.local |
| Идемпотентность | PASS | Повторный native запуск дал байт-в-байт идентичный файл |
| Визуальный просмотр | PASS | Оба overview, изменённый участок EA-00 и все 18 фрагментов PE при масштабе 100%; отсутствующих SVG-подписей 0 |
| Испытания MVP, конкурентов, спроса, TCO | NOT RUN | Выполнены только концептуальные синтетические примеры; преимущество и рынок не доказаны |
| Публикация модели | PASS | jArchi/ACLI, резервная копия, сверка исходного хеша, атомарная замена рабочей модели |

SHA-256 опубликованного файла: `1fafe8d76649647b9eaee544fb5f7635299bc8029b2fc2ae88be408f3bf42fac`.

[acceptance.json](PR2-PE/acceptance.json), [native-result.json](PR2-PE/native-result.json), [structural-validation.json](PR2-PE/structural-validation.json), [view-contract-validation.json](PR2-PE/view-contract-validation.json), [visual-review.json](PR2-PE/visual-review.json), [package-checks.json](PR2-PE/package-checks.json), [publication.json](PR2-PE/publication.json).

Логи исходных примеров: [optimize_demo.log](PR2-PE/optimize_demo.log), [calendar_demo.log](PR2-PE/calendar_demo.log), [validate_package.log](PR2-PE/validate_package.log). Скрипты пакета запущены без изменения исходников с PYTHONUTF8=1: их Path.read_text() без явной кодировки иначе зависит от Windows CP1251. Проверка не эквивалентна промышленному оптимизатору или MVP.

Поля NOT RUN в логе validate_package.py и XML-валидаторе описывают пределы этих инструментов. Фактический native roundtrip/метамодель и визуальный просмотр подтверждены отдельными файлами выше. Физический двойной щелчок по ссылке не выполнялся. Для ручной проверки открыть models/sbertech.archimate в Archi, открыть EA-00, дважды щёлкнуть по карточке ProductExit рядом с ChangeTwin и по обратной ссылке EA-00. Не сохранять поверх файла старый экземпляр из ранее открытого GUI.
