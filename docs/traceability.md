# Матрица трассируемости

Матрица связывает функции IDEF0, потоки DFD, задачи BPMN и сущности ER с реализацией. Пути API указаны относительно корня сервера. Проверки находятся в [core/tests.py](../core/tests.py), обработчики в [core/api.py](../core/api.py).

## IDEF0

| Артефакт | Где описан | Где реализован |
| --- | --- | --- |
| A0 · Учёт хозяйства | [IDEF0](idef0.md) | Django API, React, core/services.py |
| A1 · Проверять доступ | [IDEF0](idef0.md) | LoginView, FarmPermission, /api/session/login/, /api/me/ |
| A2 · Вести учёт | [IDEF0](idef0.md) | AssetViewSet, FinanceViewSet, TaskViewSet |
| A21 · Учитывать объекты | [IDEF0](idef0.md) | /api/assets/, AssetSerializer |
| A22 · Учитывать финансы | [IDEF0](idef0.md) | /api/finance/, /api/finance/summary/ |
| A23 · Учитывать задачи | [IDEF0](idef0.md) | /api/tasks/, /api/tasks/<id>/complete/ |
| A3 · Оценивать состояние | [IDEF0](idef0.md) | /api/readings/, /api/alerts/, active_alerts |
| A4 · Подбирать каталог | [IDEF0](idef0.md) | /api/subsidies/, Django Admin |

## DFD

| Поток или хранилище | Где описан | Где реализован |
| --- | --- | --- |
| E1 → P0 · Учётные данные | [D0](dfd.md) | POST /api/session/login/ |
| E1 → P0 · Записи и запросы | [D0](dfd.md) | /api/assets/, /api/finance/, /api/tasks/ |
| E1 → P0 · Показания | [D0](dfd.md) | POST /api/readings/ |
| P0 → E1 · Сессия | [D0](dfd.md) | Django sessions, LoginView |
| P0 → E1 · Списки, баланс, статусы | [D0](dfd.md) | /api/assets/, /api/finance/summary/, /api/tasks/ |
| P0 → E1 · Уведомления | [D0](dfd.md) | /api/alerts/, active_alerts |
| P0 → E1 · Подборка | [D0](dfd.md) | /api/subsidies/ |
| E2 → P0 · Изменения каталога | [D0](dfd.md) | Django Admin, core_subsidy |
| P0 → E2 · Данные каталога | [D0](dfd.md) | Django Admin, core_subsidy |
| E1 ↔ P1 · Учётные данные, сессия | [D1](dfd.md) | /api/session/login/, /api/me/ |
| P1 ↔ D1 · Профиль и права | [D1](dfd.md) | auth_user, core_farm, core_membership |
| E1 ↔ P2 · Записи, запросы, списки | [D1](dfd.md) | /api/assets/, /api/finance/, /api/tasks/ |
| P2 ↔ D2 · Изменения и записи учёта | [D1](dfd.md) | core_asset, core_financeentry, core_task |
| E1 ↔ P3 · Показания, история, уведомления | [D1](dfd.md) | /api/readings/, /api/alerts/ |
| P3 ↔ D3 · Показания и настройки | [D1](dfd.md) | core_sensor, core_reading |
| D2 → P3 · Сроки задач | [D1](dfd.md) | core_task, active_alerts |
| E1 ↔ P4 · Запрос и подборка | [D1](dfd.md) | /api/subsidies/ |
| E2 ↔ P4 · Изменения и данные каталога | [D1](dfd.md) | Django Admin, core_subsidy |
| P4 ↔ D4 · Записи каталога | [D1](dfd.md) | core_subsidy, SubsidyViewSet |
| D2 → P4 · Категории объектов | [D1](dfd.md) | core_asset.category, SubsidyViewSet |
| E1 ↔ P2.1 ↔ D2.1 · Объекты и изменения | [D2](dfd.md) | /api/assets/, core_asset |
| E1 ↔ P2.2 ↔ D2.2 · Операции и баланс | [D2](dfd.md) | /api/finance/, core_financeentry |
| E1 ↔ P2.3 ↔ D2.3 · Задачи и статусы | [D2](dfd.md) | /api/tasks/, core_task |

## BPMN

| Задача или решение | Где описано | Где реализован |
| --- | --- | --- |
| B1 · Ввести показание | [BPMN](bpmn.md) | Форма мониторинга, frontend/src/main.jsx |
| B1 · Проверить данные и доступ | [BPMN](bpmn.md) | FarmPermission, ReadingSerializer |
| B1 · Доступ? | [BPMN](bpmn.md) | FarmPermission, выборка датчика по хозяйству |
| B1 · Верно? | [BPMN](bpmn.md) | ReadingSerializer, ответ 400 при ошибке |
| B1 · Исправить показание | [BPMN](bpmn.md) | Действие пользователя в форме |
| B1 · Сообщить об отказе | [BPMN](bpmn.md) | Ответ 403 или 404, сообщение интерфейса |
| B1 · Сохранить показание | [BPMN](bpmn.md) | POST /api/readings/, core_reading |
| B1 · Норма? | [BPMN](bpmn.md) | ReadingSerializer.get_in_range, active_alerts |
| B1 · Показать норму | [BPMN](bpmn.md) | Таблица мониторинга в React |
| B1 · Показать уведомление | [BPMN](bpmn.md) | /api/alerts/, обзор и раздел уведомлений |

## ER

| Сущность | Где описана | Где реализована |
| --- | --- | --- |
| Farm | [ER1](data-model.md) | Farm, core_farm |
| Membership | [ER1](data-model.md) | Membership, core_membership |
| Asset | [ER1](data-model.md) | Asset, core_asset |
| FinanceEntry | [ER1](data-model.md) | FinanceEntry, core_financeentry |
| Task | [ER1](data-model.md) | Task, core_task |
| Sensor | [ER1](data-model.md) | Sensor, core_sensor |
| Reading | [ER1](data-model.md) | Reading, core_reading |
| Subsidy | [ER1](data-model.md) | Subsidy, core_subsidy |
| User · внешняя модель | [ER1](data-model.md) | Django auth, auth_user |

## Требования

| Артефакт | Где описан | Где реализован |
| --- | --- | --- |
| ФТ-01–02 · Вход и доступ | [Описание](project-description.md) | LoginView, FarmPermission, farm_access |
| ФТ-03–04 · Объекты и поиск | [Описание](project-description.md) | AssetViewSet, React, тест test_asset_crud_validation_and_search |
| ФТ-05 · Финансы | [Описание](project-description.md) | FinanceViewSet.summary |
| ФТ-06 · Задачи | [Описание](project-description.md) | TaskViewSet.complete |
| ФТ-07–08 · Уведомления и показания | [Описание](project-description.md) | active_alerts, ReadingViewSet |
| ФТ-09 · Субсидии | [Описание](project-description.md) | SubsidyViewSet |
| ФТ-10 · Назначение роли | [Описание](project-description.md) | MembershipViewSet, OwnerOnly |
| НФТ · Проверки и запуск | [Описание](project-description.md) | [Безопасность](security.md), [тесты](testing.md), README |
