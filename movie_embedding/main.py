import os
import json
import random
import logging
import sys
from pathlib import Path
from datetime import datetime
from config import settings
from embedder import Embedder
from milvus_client import MilvusClient
from llm_parser import MovieParser

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


def load_and_parse_movies(md_dir: Path, sample_size: int = 100):
    print(f"Проверка папки с файлами: {md_dir}")

    if not md_dir.exists():
        print(f"ОШИБКА: Папка не найдена: {md_dir}")
        logger.error(f"Папка не найдена: {md_dir}")
        return []

    files = list(md_dir.glob("*.json"))
    logger.info(f"Найдено {len(files)} файлов")
    print(f"Найдено {len(files)} .json файлов")

    if not files:
        print("Нет .json файлов в папке")
        return []

    if len(files) > sample_size:
        files = random.sample(files, sample_size)
        print(f"Взята случайная выборка: {len(files)} файлов")
    else:
        files = files[:sample_size]
        print(f"Обрабатываем все {len(files)} файлов")

    logger.info(f"Обрабатываем {len(files)} файлов через LLM")

    parser = MovieParser()
    movies = []

    for i, file_path in enumerate(files, 1):
        print(f"[{i}/{len(files)}] Обработка: {file_path.name}")
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"   Длина текста: {len(content)} символов")

            parsed = parser.parse(content)

            if parsed and parsed.get('title') and parsed.get('description'):
                movies.append({
                    'title': parsed['title'],
                    'description': parsed['description'][:5000],
                    'source': file_path.name,
                    'year': parsed.get('year'),
                    'genre': parsed.get('genre')
                })
                print(f"   OK: {parsed['title']}")
                logger.info(f" {file_path.name} -> {parsed['title']}")
            else:
                print(f"   ПРЕДУПРЕЖДЕНИЕ: Не удалось извлечь данные")
                logger.warning(f" Не удалось извлечь данные из {file_path.name}")

        except Exception as e:
            print(f"   ОШИБКА: {e}")
            logger.error(f"Ошибка при обработке {file_path.name}: {e}")

    logger.info(f"Загружено {len(movies)} фильмов")
    print(f"Загружено {len(movies)} фильмов")
    return movies


def index_mode():
    print("\n" + "="*60)
    print("ЗАПУСК ИНДЕКСАЦИИ ФИЛЬМОВ")
    print("="*60)
    logger.info("Запуск индексации фильмов через LLM")

    print(f"\nПапка с файлами: {settings.MD_DIR}")

    movies = load_and_parse_movies(settings.MD_DIR, settings.SAMPLE_SIZE)
    if not movies:
        logger.error("Нет данных для индексации")
        print("Нет данных для индексации. Проверь папку data/md/")
        return

    print(f"\nИнициализация эмбеддера...")
    logger.info("Загрузка эмбеддера...")
    try:
        embedder = Embedder(settings.EMBED_MODEL_PATH)
        print("Эмбеддер загружен")
    except Exception as e:
        print(f"Ошибка загрузки эмбеддера: {e}")
        logger.error(f"Ошибка загрузки эмбеддера: {e}")
        return

    print("Векторизация описаний...")
    logger.info("Векторизация описаний...")
    descriptions = [m['description'] for m in movies]
    try:
        vectors = embedder.embed(descriptions)
        print(f"Векторизовано {len(vectors)} описаний")
    except Exception as e:
        print(f"Ошибка векторизации: {e}")
        logger.error(f"Ошибка векторизации: {e}")
        return

    print("Сохранение в Milvus...")
    logger.info("Сохранение в Milvus...")
    try:
        db = MilvusClient(
            settings.COLLECTION_NAME,
            settings.EMBED_DIM,
            uri=settings.MILVUS_URI
        )
        db.insert(
            titles=[m['title'] for m in movies],
            descriptions=descriptions,
            vectors=vectors
        )
        print(f"Сохранено {len(movies)} фильмов в коллекцию {settings.COLLECTION_NAME}")
        logger.info(f"Сохранено {len(movies)} фильмов в коллекцию {settings.COLLECTION_NAME}")
    except Exception as e:
        print(f"Ошибка сохранения в Milvus: {e}")
        logger.error(f"Ошибка сохранения в Milvus: {e}")
        return

    print("\nИндексация завершена. Теперь можно запустить поиск:")
    print("  python main.py --search-only")


def search_mode():
    print("\n" + "="*60)
    print("ПОИСК ФИЛЬМОВ")
    print("="*60)

    print("Загрузка эмбеддера...")
    try:
        embedder = Embedder(settings.EMBED_MODEL_PATH)
        print("Эмбеддер загружен")
    except Exception as e:
        print(f"Ошибка загрузки эмбеддера: {e}")
        return

    print("Подключение к Milvus...")
    try:
        db = MilvusClient(
            settings.COLLECTION_NAME,
            settings.EMBED_DIM,
            uri=settings.MILVUS_URI
        )
        print("Подключено")
    except Exception as e:
        print(f"Ошибка подключения к Milvus: {e}")
        return

    print("\nВведите запрос, чтобы найти похожие фильмы.")
    print("Для выхода введите 'exit'\n")

    while True:
        query = input("Запрос: ").strip()
        if query.lower() == 'exit':
            print("пока!")
            break
        if not query:
            continue

        query_vector = embedder.embed_query(query)
        results = db.search(query_vector, top_k=settings.TOP_K)

        # Сохраняем результат
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results/search_result_{timestamp}.json"
        os.makedirs("results", exist_ok=True)

        output_data = {
            "query": query,
            "timestamp": timestamp,
            "results": results
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        print(f"Результат сохранён в {filename}")

        print(f"\nРезультаты по запросу: '{query}'")
        print("-" * 50)
        if not results:
            print("   Ничего не найдено.")
        else:
            for i, result in enumerate(results, 1):
                print(f"{i}. {result['title']}")
                print(f"   Сходство: {result['score']:.4f}")
                desc = result['description'][:200]
                if len(result['description']) > 200:
                    desc += "..."
                print(f"   {desc}")
                print()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--search-only":
        search_mode()
    else:
        index_mode()


if __name__ == "__main__":
    main()