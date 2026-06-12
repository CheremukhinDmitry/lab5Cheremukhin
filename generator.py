import csv
import random
import struct

# Бинарный формат: book_id(8) year(4) pages(4) copies(4)
#                  price(8) rating(8) genre(16) language(16)
# Итого: 68 байт
BINARY_FORMAT = "=qiiidd16s16s"
RECORD_SIZE   = struct.calcsize(BINARY_FORMAT)

COLUMNS = [
    "book_id", "year", "pages", "copies",
    "price", "rating", "genre", "language"
]

GENRES = [
    "Fiction", "Science", "History", "Fantasy",
    "Mystery", "Romance", "Horror", "Biography"
]

LANGUAGES = [
    "Russian", "English", "German", "French",
    "Spanish", "Italian", "Chinese", "Japanese"
]


def _random_row(bid):
    return {
        "book_id":  bid,
        "year":     random.randint(1800, 2024),
        "pages":    random.randint(50, 1500),
        "copies":   random.randint(100, 1_000_000),
        "price":    round(random.uniform(1.0, 9999.0), 2),
        "rating":   round(random.uniform(0.0, 10.0), 2),
        "genre":    random.choice(GENRES),
        "language": random.choice(LANGUAGES),
    }


def pack_record(row):
    """Упаковывает словарь записи в байты."""
    return struct.pack(
        BINARY_FORMAT,
        int(row["book_id"]),
        int(row["year"]),
        int(row["pages"]),
        int(row["copies"]),
        float(row["price"]),
        float(row["rating"]),
        str(row["genre"]).encode()[:16].ljust(16, b"\x00"),
        str(row["language"]).encode()[:16].ljust(16, b"\x00"),
    )


def unpack_record(data):
    """Распаковывает байты в словарь записи."""
    bid, year, pages, copies, price, rating, genre_b, lang_b = \
        struct.unpack(BINARY_FORMAT, data)
    return {
        "book_id":  bid,
        "year":     year,
        "pages":    pages,
        "copies":   copies,
        "price":    price,
        "rating":   rating,
        "genre":    genre_b.rstrip(b"\x00").decode(),
        "language": lang_b.rstrip(b"\x00").decode(),
    }


def generate_csv(output_file, target_gb, progress_callback=None):
    """Генерирует CSV-файл заданного размера."""
    target_bytes = int(target_gb * 1024 ** 3)
    batch_size   = 50_000
    buf_size     = 8 * 1024 * 1024

    with open(output_file, "w", encoding="utf-8",
              newline="", buffering=buf_size) as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS,
                                lineterminator="\n")
        writer.writeheader()
        bid = 1
        while f.tell() < target_bytes:
            writer.writerows(_random_row(bid + i) for i in range(batch_size))
            bid += batch_size
            if progress_callback:
                progress_callback(min(f.tell() / target_bytes * 100, 99))

    if progress_callback:
        progress_callback(100)


def generate_bin(output_file, target_gb, progress_callback=None):
    """Генерирует бинарный файл заданного размера."""
    target_bytes = int(target_gb * 1024 ** 3)
    batch_size   = 50_000
    buf_size     = 8 * 1024 * 1024

    with open(output_file, "wb", buffering=buf_size) as f:
        bid = 1
        while f.tell() < target_bytes:
            batch = bytearray()
            for i in range(batch_size):
                batch += pack_record(_random_row(bid + i))
            f.write(batch)
            bid += batch_size
            if progress_callback:
                progress_callback(min(f.tell() / target_bytes * 100, 99))

    if progress_callback:
        progress_callback(100)