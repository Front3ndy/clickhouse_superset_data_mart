import os
import csv

import itertools
from collections.abc import Iterator
from decimal import Decimal

from faker import Faker

from models import User


class UserGenerator:
    """
    Генератор записей о пользователях для таблицы User
    Класс генерирует списки, одиночные строки, батчи данных из моделей pydantic Product.
    Данные генерируются при помощи библиотеки faker
    """

    def __init__(self, locale: str = 'en_US', seed: int | None = None):
        self.fake_gen = Faker(locale=locale)

        if seed is not None:
            self.fake_gen.seed_instance(seed=seed)

    def generate_row(self, user_id: int) -> User:
        return User(
            id=user_id,
            username=f"{self.fake_gen.user_name()}_{user_id}",
            email=f"user_{user_id}@example.com",
            phone_number=f"+1555{user_id:07d}",
            is_verified=self.fake_gen.pybool(),
            bank_account=f"TEST_ACCOUNT_{user_id:010d}",
            rating=self.fake_gen.pyfloat(
                min_value=1.0,
                max_value=5.0,
                right_digits=1,
            ),
            password_hash=self.fake_gen.password(
                length=24,
                special_chars=True,
                digits=True,
                upper_case=True,
                lower_case=True,
            ),
            wallet=f"wallet_{user_id:010d}"
        )

    def generate_batches(self, count: int, batch_size: int = 16, start_id: int = 1) -> Iterator[list[User]]:
        batch = []

        for user_id in range(start_id, start_id + count):
            batch.append(self.generate_row(user_id))

            if len(batch) >= batch_size:
                yield batch
                batch = []

        if batch:
            yield batch    

    def generate_users(self, count: int, start_id: int = 1) -> list[User]:
        return [
            self.generate_row(user_id=user_id) for user_id in range(start_id, start_id+count)
        ]

    def generate_to_csv(
        self,
        filename: str,
        count: int,
        batch_size: int = 1000,
        start_id: int = 1,
    ) -> None:
        total_batches = (count + batch_size - 1) // batch_size
        total_written = 0

        print("=" * 60)
        print("Starting user generation")
        print(f"Target users : {count:,}")
        print(f"Batch size   : {batch_size:,}")
        print(f"Total batches: {total_batches:,}")
        print(f"Output file  : {filename}")
        print("=" * 60)

        fieldnames = [
            "id",
            "username",
            "email",
            "phone_number",
            "is_verified",
            "bank_account",
            "rating",
            "password_hash",
            "created_at",
            "wallet",
        ]

        file_exists = os.path.exists(filename)
        file_has_data = file_exists and os.path.getsize(filename) > 0

        with open(
            filename,
            mode="a",
            newline="",
            encoding="utf-8",
        ) as csv_file:
            writer = csv.DictWriter(
                csv_file,
                fieldnames=fieldnames,
            )

            # Заголовок пишем только для нового / пустого файла.
            if not file_has_data:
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
                    for user in batch:
                        writer.writerow(user.model_dump())

                    # Принудительно записываем данные на диск.
                    csv_file.flush()

                    total_written += len(batch)

                    progress = total_written / count * 100

                    print(
                        f"[OK] "
                        f"Batch {batch_number}/{total_batches} | "
                        f"Added: {len(batch):,} | "
                        f"Total: {total_written:,}/{count:,} "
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

        print("=" * 60)
        print("Generation completed")
        print(f"Total users : {total_written:,}")
        print(f"Output file : {filename}")
        print("=" * 60)


if __name__ == '__main__':
    generator = UserGenerator(seed=42)

    generator.generate_to_csv(
        filename="users.csv",
        count=100_000,
        batch_size=5_000,
    )