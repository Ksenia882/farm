# Матрица трассируемости

Таблица связывает проектные артефакты с реализацией. Названия процессов совпадают с идентификаторами диаграмм.

| Артефакт | Где описан | Где реализован |
| --- | --- | --- |
| A1 / D1.1 — доступ | [IDEF0](idef0.md), [DFD](dfd.md) | core/api.py: LoginView, FarmPermission; core/services.py: farm_access |
| A21 / D2.1 — объекты | [IDEF0](idef0.md), [DFD](dfd.md) | AssetViewSet, /api/assets/, frontend/src/main.jsx |
| A22 / D2.2 — финансы | [IDEF0](idef0.md), [DFD](dfd.md) | FinanceViewSet, /api/finance/summary/ |
| A23 / D2.3 — задачи | [IDEF0](idef0.md), [DFD](dfd.md) | TaskViewSet, /api/tasks/<id>/complete/ |
| A3 / D1.3 — мониторинг | [IDEF0](idef0.md), [BPMN](bpmn.md) | SensorViewSet, ReadingViewSet, active_alerts |
| D1.4 — каталог | [DFD](dfd.md) | SubsidyViewSet, Django Admin |
| B1 — ввод показания | [BPMN](bpmn.md) | /api/readings/, ReadingSerializer, /api/alerts/ |
| M1 — область | [Карта](mind-map.md) | Разделы React, модели core/models.py |
| ER1 — хозяйство | [Модель](data-model.md) | Farm, таблица core_farm |
| ER1 — назначение | [Модель](data-model.md) | Membership, таблица core_membership |
| ER1 — объект | [Модель](data-model.md) | Asset, таблица core_asset |
| ER1 — операция | [Модель](data-model.md) | FinanceEntry, таблица core_financeentry |
| ER1 — задача | [Модель](data-model.md) | Task, таблица core_task |
| ER1 — датчик | [Модель](data-model.md) | Sensor, таблица core_sensor |
| ER1 — показание | [Модель](data-model.md) | Reading, таблица core_reading |
| ER1 — субсидия | [Модель](data-model.md) | Subsidy, таблица core_subsidy |
| DFD — учётные данные | [DFD](dfd.md) | /api/session/login/, таблицы Django auth |
| DFD — записи и баланс | [DFD](dfd.md) | /api/assets/, /api/finance/, /api/tasks/ |
| DFD — показания и уведомления | [DFD](dfd.md) | /api/readings/, /api/alerts/ |
| DFD — каталог | [DFD](dfd.md) | /api/subsidies/, Django Admin |
| B1 — физическое измерение | [BPMN](bpmn.md) | Действие человека вне системы |
| ФТ-01–ФТ-10 | [Описание](project-description.md) | core/api.py, core/serializers.py, frontend/src/main.jsx |
| Проверка сценариев | [План](work-plan.md) | core/tests.py, команда seed_demo |

Все предметные таблицы создаются миграциями core/migrations. Общие таблицы пользователей и сессий создаёт Django. Автоматический сбор показаний с физического оборудования и автоматический поиск субсидий относятся к перспективному развитию.
