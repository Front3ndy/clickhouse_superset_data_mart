import csv
from collections.abc import Iterator
import os

from faker import Faker

from models import Product


class ProductGenerator:
    """
    Генератор записей о продуктах для таблицы Product.

    Для учебного проекта с ClickHouse:
    - по умолчанию генерируем 100_000 товаров;
    - используем 300 брендов;
    - генерируем данные батчами;
    - сразу записываем батчи в CSV;
    - не используем fake.unique для товаров.
    """

    DEFAULT_PRODUCTS_COUNT = 100_000
    DEFAULT_BRANDS_COUNT = 300
    DEFAULT_BATCH_SIZE = 5_000

    def __init__(
        self,
        locale: str = "en_US",
        seed: int | None = None,
        brands_count: int = DEFAULT_BRANDS_COUNT,
    ):
        self.fake_gen = Faker(locale=locale)

        if seed is not None:
            self.fake_gen.seed_instance(seed)

        # LowCardinality поле.
        # Создаём фиксированный набор брендов один раз.
        self.brands = [
            self.fake_gen.company()
            for _ in range(brands_count)
        ]

    def generate_row(self, product_id: int) -> Product:
        """
        Генерирует одну строку Product.
        """

        return Product(
            id=product_id,

            title=self.fake_gen.catch_phrase(),

            description=self.fake_gen.text(
                max_nb_chars=500
            ),

            brand=self.fake_gen.random_element(
                self.brands
            ),

            manufacturer_sku=self.fake_gen.bothify(
                text="???-#####-??"
            ),
        )

    def generate_batches(
        self,
        count: int = DEFAULT_PRODUCTS_COUNT,
        batch_size: int = DEFAULT_BATCH_SIZE,
        start_id: int = 1,
    ) -> Iterator[list[Product]]:
        """
        Генерирует товары батчами.

        В памяти одновременно находится только один batch.
        """

        batch = []

        for product_id in range(
            start_id,
            start_id + count,
        ):
            batch.append(
                self.generate_row(
                    product_id=product_id
                )
            )

            if len(batch) >= batch_size:
                yield batch
                batch = []

        if batch:
            yield batch

    def generate_to_csv(
        self,
        filename: str,
        count: int = DEFAULT_PRODUCTS_COUNT,
        batch_size: int = DEFAULT_BATCH_SIZE,
        start_id: int = 1,
    ) -> None:
        """
        Генерирует товары и потоково записывает их в CSV.
        """

        if count <= 0:
            raise ValueError(
                "Количество товаров должно быть больше 0"
            )

        if batch_size <= 0:
            raise ValueError(
                "Размер batch должен быть больше 0"
            )

        total_batches = (
            count + batch_size - 1
        ) // batch_size

        total_written = 0

        fieldnames = [
            "id",
            "title",
            "description",
            "brand",
            "manufacturer_sku",
        ]

        print("=" * 70)
        print("Starting product generation")
        print(f"Target products: {count:,}")
        print(f"Brands         : {len(self.brands):,}")
        print(f"Batch size     : {batch_size:,}")
        print(f"Total batches  : {total_batches:,}")
        print(f"Output file    : {filename}")
        print("=" * 70)

        with open(
            filename,
            mode="w",
            newline="",
            encoding="utf-8",
        ) as csv_file:

            writer = csv.DictWriter(
                csv_file,
                fieldnames=fieldnames,
            )

            writer.writeheader()

            for batch_number, batch in enumerate(
                self.generate_batches(
                    count=count,
                    batch_size=batch_size,
                    start_id=start_id,
                ),
                start=1,
            ):
                try:
                    for product in batch:
                        writer.writerow(
                            product.model_dump()
                        )

                    csv_file.flush()

                    total_written += len(batch)

                    progress = (
                        total_written / count * 100
                    )

                    print(
                        f"[OK] "
                        f"Batch {batch_number}/{total_batches} | "
                        f"Added: {len(batch):,} | "
                        f"Total: "
                        f"{total_written:,}/{count:,} "
                        f"({progress:.1f}%) | "
                        f"Status: saved"
                    )

                except Exception as exc:
                    print(
                        f"[ERROR] "
                        f"Batch {batch_number}/{total_batches} | "
                        f"Total: {total_written:,} | "
                        f"Status: failed | "
                        f"{exc}"
                    )
                    raise

        print("=" * 70)
        print("Generation completed")
        print(f"Total products: {total_written:,}")
        print(f"Output file   : {filename}")
        print("=" * 70)


if __name__ == '__main__':
    generator = ProductGenerator(seed=42)
    generator.generate_to_csv(
        filename="products.csv",
    )