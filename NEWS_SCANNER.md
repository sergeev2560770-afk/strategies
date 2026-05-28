# News scanner

Сканер собирает новости из публичных RSS/Atom-лент, фильтрует их по семантическому ядру
про Trump / Iran / Israel / Hormuz / oil / war risk и сохраняет совпадения в SQLite-таблицу
`news`.

## Где новости появляются быстрее всего

Самые быстрые источники обычно не бесплатные RSS, а профессиональные wire/API:

- Reuters, AP, Bloomberg, Dow Jones/WSJ, Factiva, Refinitiv/Eikon, Bloomberg Terminal.
- Для публичного мониторинга без платной подписки быстрее всего держать несколько RSS-лент:
  AP, CNN/Fox/NBC/ABC/CBS/NPR для США; Times of Israel, Jerusalem Post, Ynetnews,
  Israel National News, Haaretz для Израиля.
- Для военной/энергетической темы полезны контекстные ленты BBC Middle East/World.

## Запуск

Из папки проекта:

```powershell
cd C:\Users\User\CodexProjects\strategies\Pavel_OMNI_Lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Один проход:

```powershell
$env:PYTHONPATH="src"
python -m omni_lab.services.news_scanner --once
```

Один проход без скачивания полного текста статей, только RSS summary:

```powershell
$env:PYTHONPATH="src"
python -m omni_lab.services.news_scanner --once --no-article-fetch
```

Постоянный мониторинг каждые 2 минуты:

```powershell
$env:PYTHONPATH="src"
python -m omni_lab.services.news_scanner --interval 120
```

Результат сохраняется в `data/omni_lab.sqlite`, таблица `news`.

## Настройка

Основной файл:

```text
13_configs/news_keywords.yml
```

В нем можно:

- добавлять/удалять RSS-источники;
- расширять `semantic_core`;
- поднимать важность через `importance_rules`;
- отключать сомнительные источники удалением строки из `sources`.

## Замечания

Публичные RSS часто отдают только заголовок и краткое описание. Сканер пробует извлечь текст
со страницы статьи, но сайты могут блокировать парсинг, менять HTML или закрывать текст paywall.
В таком случае будет сохранен RSS summary и URL на оригинал.
