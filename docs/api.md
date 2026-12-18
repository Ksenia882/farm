# REST API

Базовый адрес локального сервера — `http://127.0.0.1:8000/api/`. Django REST Framework возвращает JSON. В разработке Vite проксирует запросы /api на Django. Для изменяющих запросов с сессией требуется CSRF-токен.

## Вход

| Метод | Путь | Доступ | Результат |
| --- | --- | --- | --- |
| GET | /api/session/csrf/ | Все | Cookie и csrfToken |
| POST | /api/session/login/ | Все, с CSRF | Вход по username и password |
| POST | /api/session/logout/ | Вошедший, с CSRF | Завершение сессии, 204 |
| GET | /api/me/ | Вошедший | username, farm, role, is_staff |
| GET | /api/alerts/ | Вошедший | Активные уведомления хозяйства |

Сначала получите токен через /session/csrf/. Передайте cookie и заголовок X-CSRFToken при входе. После входа Django меняет токен, поэтому запросите его снова. React выполняет эти шаги автоматически. Уведомления имеют type, id и message.

## Ресурсы

Для коллекций assets, finance, tasks и sensors доступны GET и POST. Для отдельной записи `/api/<ресурс>/<id>/` доступны GET, PUT, PATCH и DELETE. Владелец и управляющий могут изменять записи своего хозяйства, наблюдатель может читать. Сервер не принимает идентификатор хозяйства из формы. При создании он берётся из сессии.

| Ресурс | Поля записи | Примечания |
| --- | --- | --- |
| /api/assets/ | category, name, location, quantity, unit, date, notes | category: animals, crops, equipment, stock. Параметры GET category и q фильтруют список |
| /api/finance/ | name, kind, amount, date, notes | kind: income или expense, сумма больше нуля |
| /api/tasks/ | name, due_date, status, notes | status доступен только для чтения |
| /api/sensors/ | asset, name, unit, minimum, maximum | asset должен принадлежать хозяйству; минимум не больше максимума |

У каждой записи есть id. Поля date и notes у объекта необязательны. Для изменения можно передать только нужные поля через PATCH. Пример создания объекта:

```json
{"category":"animals","name":"Куры","location":"Птичник","quantity":"120","unit":"гол."}
```

## Дополнительные маршруты

| Метод | Путь | Доступ | Результат |
| --- | --- | --- | --- |
| GET | /api/finance/summary/ | Все роли хозяйства | income, expense, balance |
| POST | /api/tasks/<id>/complete/ | Владелец, управляющий | Статус done |
| GET, POST | /api/readings/ | Чтение всем ролям, запись владельцу и управляющему | История и ввод показаний |
| GET | /api/readings/<id>/ | Все роли хозяйства | Одно показание |
| GET | /api/subsidies/ | Все роли хозяйства | Каталог по категориям объектов |
| GET | /api/subsidies/<id>/ | Все роли хозяйства | Одна запись каталога |
| GET, POST | /api/members/ | Владелец | Список и назначение ролей |
| GET, PUT, PATCH, DELETE | /api/members/<id>/ | Владелец | Управление назначением |

POST /api/readings/ принимает sensor и value. GET поддерживает параметр sensor. Ответ дополнен sensor_name, unit, created и in_range. Показания доступны для добавления и просмотра. Каталог субсидий редактируется через Django Admin. Для назначения участника передайте username и role со значением manager или viewer. PATCH позволяет изменить role.

## Ошибки

Ответ 400 означает ошибку полей или бизнес-правила. Ответ 403 означает отсутствие доступа или неверный CSRF-токен. Ответ 404 используется для отсутствующей или чужой записи. Ответ 405 означает неподдерживаемый метод. При превышении лимита входа возможен ответ 429. Интерфейс выводит сообщение об ошибке формы.
