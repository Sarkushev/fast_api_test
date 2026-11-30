# Тест-кейсы Shop API

Всего тестовых функций: 77, запусков (с учётом параметров): 173.

| Файл | Класс | Тип | Тест | Запусков | Описание |
|------|-------|-----|------|----------|----------|
| test_create.py | TestCreatePositive | positive | `test_create_returns_201_and_product` | 1 | Создание возвращает 201, новый id и заголовок Location |
| test_create.py | TestCreatePositive | positive | `test_created_product_is_available_in_detail` | 1 | Созданный товар открывается через DETAIL |
| test_create.py | TestCreatePositive | positive | `test_created_product_increases_total` | 1 | После создания total в списке равен 13 |
| test_create.py | TestCreatePositive | positive | `test_zero_stock_means_out_of_stock` | 1 | При stock=0 товар создаётся с in_stock=false |
| test_create.py | TestCreatePositive | positive | `test_default_stock_is_zero` | 1 | Если stock не передан, он равен 0 |
| test_create.py | TestCreatePositive | positive | `test_name_is_stripped` | 1 | Пробелы по краям названия обрезаются |
| test_create.py | TestCreatePositive | positive | `test_boundary_values_are_accepted` | 5 | Граничные допустимые значения принимаются |
| test_create.py | TestCreateNegative | negative | `test_invalid_data_returns_422` | 16 | Некорректные данные дают 422 и список проблемных полей |
| test_create.py | TestCreateNegative | negative | `test_invalid_data_does_not_create_product` | 16 | После отклонённого запроса новых товаров нет |
| test_create.py | TestCreateNegative | negative | `test_duplicate_name_returns_409` | 1 | Товар с уже существующим названием (регистр не важен) даёт 409 |
| test_create.py | TestCreateNegative | negative | `test_malformed_json_returns_422` | 1 | Сломанный JSON в теле запроса даёт 422 |
| test_create.py | TestCreateNegative | negative | `test_missing_body_returns_422` | 1 | Запрос без тела даёт 422 |
| test_detail.py | TestDetailPositive | positive | `test_detail_returns_product` | 1 | DETAIL возвращает 200 и все поля товара |
| test_detail.py | TestDetailPositive | positive | `test_detail_matches_list_item` | 1 | Карточка товара совпадает с его записью в списке |
| test_detail.py | TestDetailPositive | positive | `test_detail_of_out_of_stock_product` | 1 | Товар без наличия: stock равен 0, in_stock равен false |
| test_detail.py | TestDetailPositive | positive | `test_detail_of_every_seed_product` | 12 | Все 12 товаров открываются, id в ответе совпадает с запрошенным |
| test_detail.py | TestDetailNegative | negative | `test_nonexistent_product_returns_404` | 1 | Несуществующий товар даёт 404 и понятное сообщение |
| test_detail.py | TestDetailNegative | negative | `test_very_large_id_returns_404` | 1 | Очень большой id даёт 404, а не ошибку сервера |
| test_detail.py | TestDetailNegative | negative | `test_invalid_id_returns_422` | 4 | id не из положительных целых чисел даёт 422 |
| test_detail.py | TestDetailNegative | negative | `test_error_body_structure` | 1 | Тело ошибки содержит status, code и message |
| test_detail.py | TestDetailNegative | negative | `test_post_to_detail_is_not_allowed` | 1 | POST на адрес карточки даёт 405 |
| test_docs.py | TestDocumentation | positive | `test_swagger_ui_is_available` | 1 | Страница Swagger UI (/docs) открывается |
| test_docs.py | TestDocumentation | positive | `test_redoc_is_available` | 1 | Страница ReDoc (/redoc) открывается |
| test_docs.py | TestDocumentation | positive | `test_openapi_schema_is_available` | 1 | Схема OpenAPI (/openapi.json) доступна и содержит название API |
| test_docs.py | TestDocumentation | positive | `test_list_and_detail_are_documented` | 1 | В документации описаны LIST (/products) и DETAIL (/products/{product_id}) |
| test_docs.py | TestDocumentation | positive | `test_list_query_parameters_are_documented` | 1 | Описаны все параметры LIST: фильтры, поиск и пагинация |
| test_docs.py | TestDocumentation | positive | `test_error_responses_are_documented` | 3 | В документации перечислены коды ошибок для каждого адреса |
| test_docs.py | TestDocumentation | positive | `test_create_documents_201_and_conflict` | 1 | Для создания товара описаны ответы 201, 409 и 422 |
| test_errors.py | TestServiceHealth | positive | `test_health_returns_ok` | 1 | GET /health возвращает 200 и status=ok |
| test_errors.py | TestClientErrors | negative | `test_unknown_path_returns_404_json` | 3 | Несуществующий адрес даёт 404 в JSON-формате API |
| test_errors.py | TestClientErrors | negative | `test_method_not_allowed_returns_405` | 6 | Неразрешённый метод даёт 405 и заголовок Allow |
| test_errors.py | TestClientErrors | negative | `test_validation_error_details_name_the_field` | 1 | В 422 указано, какое именно поле неверно |
| test_errors.py | TestClientErrors | negative | `test_all_errors_share_one_structure` | 6 | Все ошибки имеют один формат: error.status, error.code, error.message |
| test_errors.py | TestServerErrors | negative | `test_internal_error_on_list_returns_500` | 1 | Сбой хранилища при LIST даёт 500 в JSON и не раскрывает причину |
| test_errors.py | TestServerErrors | negative | `test_internal_error_on_detail_returns_500` | 1 | Сбой хранилища при DETAIL даёт 500 |
| test_errors.py | TestServerErrors | negative | `test_internal_error_on_create_returns_500` | 1 | Сбой хранилища при создании товара даёт 500 |
| test_errors.py | TestServerErrors | negative | `test_service_recovers_after_internal_error` | 1 | После внутренней ошибки сервис продолжает отвечать |
| test_errors.py | TestServerErrors | negative | `test_internal_error_response_is_json` | 1 | Ответ 500 имеет JSON-формат, а не HTML-заглушку |
| test_list.py | TestListPositive | positive | `test_list_returns_200_and_json` | 1 | LIST отвечает 200 и возвращает JSON |
| test_list.py | TestListPositive | positive | `test_list_response_structure` | 1 | В ответе есть поля total, limit, offset и items |
| test_list.py | TestListPositive | positive | `test_default_pagination` | 1 | По умолчанию limit=10, offset=0; всего товаров 12 |
| test_list.py | TestListPositive | positive | `test_item_structure_and_types` | 1 | Каждый товар содержит id, name, price, category, stock, in_stock нужных типов |
| test_list.py | TestListPositive | positive | `test_items_sorted_by_id` | 1 | Товары отсортированы по возрастанию id |
| test_list.py | TestListPositive | positive | `test_limit_changes_page_size` | 1 | Параметр limit задаёт размер страницы |
| test_list.py | TestListPositive | positive | `test_offset_returns_next_page` | 1 | offset=10 возвращает последние два товара |
| test_list.py | TestListPositive | positive | `test_offset_beyond_total_returns_empty_items` | 1 | offset за пределами списка даёт пустой items, но total сохраняется |
| test_list.py | TestListPositive | positive | `test_limit_boundaries` | 2 | Граничные значения limit: 1 и 100 допустимы |
| test_list.py | TestListPositive | positive | `test_filter_by_category` | 3 | Фильтр по категории возвращает только её товары |
| test_list.py | TestListPositive | positive | `test_filter_by_unknown_category_returns_empty_list` | 1 | Неизвестная категория даёт пустой список, а не ошибку |
| test_list.py | TestListPositive | positive | `test_filter_in_stock_true` | 1 | in_stock=true возвращает только товары в наличии |
| test_list.py | TestListPositive | positive | `test_filter_in_stock_false` | 1 | in_stock=false возвращает только товары без наличия |
| test_list.py | TestListPositive | positive | `test_filter_by_min_price` | 1 | min_price=5000 оставляет два самых дорогих товара |
| test_list.py | TestListPositive | positive | `test_filter_by_max_price` | 1 | max_price=800 включает границу (цена 800 входит) |
| test_list.py | TestListPositive | positive | `test_filter_by_price_range` | 1 | Диапазон цен 700–1000 включает обе границы |
| test_list.py | TestListPositive | positive | `test_search_is_case_insensitive` | 2 | Поиск по названию не зависит от регистра |
| test_list.py | TestListPositive | positive | `test_combined_filters` | 1 | Фильтры работают вместе: категория, наличие и цена |
| test_list.py | TestListPositive | positive | `test_total_ignores_pagination` | 1 | total считается по всем найденным товарам, а не только по странице |
| test_list.py | TestListPositive | positive | `test_unknown_query_parameter_is_ignored` | 1 | Неизвестный параметр запроса игнорируется |
| test_list.py | TestListNegative | negative | `test_invalid_query_returns_422` | 9 | Неверное значение параметра даёт 422 и описание ошибки |
| test_list.py | TestListNegative | negative | `test_min_price_greater_than_max_price_returns_400` | 1 | min_price больше max_price даёт 400 |
| test_price.py | TestPricePositive | positive | `test_price_is_converted_by_rate` | 1 | Цена пересчитывается по курсу: 800 сом * 0.01 = 8.0 USD |
| test_price.py | TestPricePositive | positive | `test_default_currency_is_usd` | 1 | Если валюта не указана, запрашивается USD |
| test_price.py | TestPricePositive | positive | `test_other_currencies` | 3 | Запрошенная валюта передаётся внешнему сервису и попадает в ответ |
| test_price.py | TestPricePositive | positive | `test_upstream_is_called_with_timeout` | 1 | Запрос к внешнему сервису выполняется с ограничением по времени |
| test_price.py | TestPriceNegative | negative | `test_product_not_found_returns_404_without_upstream_call` | 1 | Несуществующий товар даёт 404, внешний сервис не вызывается |
| test_price.py | TestPriceNegative | negative | `test_invalid_currency_returns_422` | 5 | Код валюты не из трёх заглавных букв даёт 422 |
| test_price.py | TestPriceNegative | negative | `test_invalid_product_id_returns_422` | 3 | Некорректный id товара даёт 422 |
| test_price.py | TestPriceNegative | negative | `test_upstream_timeout_returns_504` | 2 | Внешний сервис не ответил вовремя: 504 Gateway Timeout |
| test_price.py | TestPriceNegative | negative | `test_upstream_unreachable_returns_503` | 2 | Нет соединения с внешним сервисом: 503 Service Unavailable |
| test_price.py | TestPriceNegative | negative | `test_upstream_server_error_returns_502` | 4 | Внешний сервис ответил ошибкой 5xx: наш ответ 502 Bad Gateway |
| test_price.py | TestPriceNegative | negative | `test_upstream_client_error_returns_502` | 4 | Внешний сервис ответил ошибкой 4xx: для нашего клиента это тоже 502 |
| test_price.py | TestPriceNegative | negative | `test_upstream_invalid_json_returns_502` | 1 | Внешний сервис вернул не JSON: 502 |
| test_price.py | TestPriceNegative | negative | `test_upstream_response_without_requested_rate_returns_502` | 4 | В ответе нет нужного курса: 502 |
| test_price.py | TestPriceNegative | negative | `test_upstream_bad_rate_returns_502` | 4 | Курс равен нулю, отрицателен или не число: 502 |
| test_price.py | TestPriceNegative | negative | `test_gateway_error_message_has_no_technical_details` | 1 | Сообщение об ошибке 502/503/504 не раскрывает внутренние подробности |
| test_price.py | TestPriceNegative | negative | `test_other_endpoints_work_after_upstream_failure` | 1 | После ошибки внешнего сервиса остальные адреса продолжают работать |
| test_price.py | TestPriceNegative | negative | `test_unexpected_exception_returns_500` | 1 | Непредвиденное исключение при работе с курсами даёт 500 без подробностей |
