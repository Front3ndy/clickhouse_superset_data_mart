from collections.abc import Iterator
import random
import csv
import os

from faker import Faker

from models import Seller


class SellerGenerator:
    """
    Генератор записей продавцов для таблицы Seller.

    Каждый пользователь из user_ids может быть связан
    только с одним продавцом.

    Связь:
        User 1 -> Seller 1
        User 2 -> Seller 2
        ...
    """

    def __init__(
        self,
        user_ids: list[int],
        locale: str = "en_US",
        seed: int | None = None,
    ):
        self.fake_gen = Faker(locale=locale)

        if seed is not None:
            self.fake_gen.seed_instance(seed)

        self.user_ids = user_ids

        # LowCardinality-поля
        self.countries = [
            "Russia",
            "Belarussia",
            "Kazachstan",
        ]

        self.ver_status = [
            "verified",
            "rejected",
            "pending",
            "suspended",
        ]

    def generate_row(
        self,
        seller_id: int,
        user_id: int,
    ) -> Seller:
        """
        Генерирует одного продавца.

        user_id передаётся явно, поэтому один User
        не может случайно получить несколько Seller.
        """

        return Seller(
            id=seller_id,
            user_id=user_id,

            seller_name=self.fake_gen.random_element([
                (
                    self.fake_gen.first_name()
                    + self.fake_gen.first_name()
                ),
                (
                    self.fake_gen.company()
                    + self.fake_gen.last_name()
                ),
                (
                    self.fake_gen.file_name()
                    + self.fake_gen.first_name()
                ),
            ]),

            legal_name=self.fake_gen.unique.company(),

            registered_address=self.fake_gen.address(),

            registration_number=self.fake_gen.bothify(
                "1############"
            ),

            registration_country=self.fake_gen.random_element(
                self.countries
            ),

            verification_status=self.fake_gen.random_element(
                self.ver_status
            ),

            rating=self.fake_gen.pyfloat(
                min_value=1.0,
                max_value=5.0,
                right_digits=1,
            ),
        )

    def generate_batches(
        self,
        batch_size: int = 100,
        start_seller_id: int = 1,
    ) -> Iterator[list[Seller]]:
        """
        Генерирует продавцов батчами.

        Каждый user_id используется ровно один раз.
        """

        batch = []

        for seller_id, user_id in enumerate(
            self.user_ids,
            start=start_seller_id,
        ):
            batch.append(
                self.generate_row(
                    seller_id=seller_id,
                    user_id=user_id,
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
        batch_size: int = 100,
        start_seller_id: int = 1,
    ) -> None:
        """
        Генерирует всех продавцов и сохраняет их в CSV.
        """

        count = len(self.user_ids)

        if count == 0:
            raise ValueError("user_ids не должен быть пустым")

        total_batches = (
            count + batch_size - 1
        ) // batch_size

        total_written = 0

        fieldnames = [
            "id",
            "user_id",
            "seller_name",
            "legal_name",
            "registered_address",
            "registration_number",
            "registration_country",
            "verification_status",
            "rating",
        ]

        print("=" * 70)
        print("Starting seller generation")
        print(f"Target sellers : {count:,}")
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
                    batch_size=batch_size,
                    start_seller_id=start_seller_id,
                ),
                start=1,
            ):
                try:
                    for seller in batch:
                        writer.writerow(
                            seller.model_dump()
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
        print(f"Total sellers: {total_written:,}")
        print(f"Output file  : {filename}")
        print("=" * 70)


if __name__ == '__main__':
    pass