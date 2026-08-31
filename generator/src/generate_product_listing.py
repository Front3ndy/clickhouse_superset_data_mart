import itertools
from collections.abc import Iterator
from decimal import Decimal
import os
import csv

from faker import Faker

from models import ProductListing
from generate_product import ProductGenerator
from generate_seller import SellerGenerator


class ProductListingGenerator:
    """
    Генератор записей о предложения проодуктов из ProductListing.
    Гарантирует уникальность пар product_id - seller_id
    Класс генерирует списки, одиночные строки, батчи данных из моделей pydantic ProductListing.
    Данные генерируются при помощи библиотеки faker
    """

    def __init__(self, locale: str = 'en_US', seed: int | None = None):
        self.fake_gen = Faker(locale=locale)

        if seed is not None:
            self.fake_gen.seed_instance(seed=seed)

        self.shown_status = ['active', 'hidden', 'out_of_stock', 'banned']

    def generate_row(self, listing_id: int, product_id: int, seller_id: int) -> ProductListing:
        return ProductListing(
            id=listing_id,
            product_id=product_id,
            seller_id=seller_id,
            price=self.fake_gen.pydecimal(
                left_digits=5, 
                right_digits=2, 
                positive=True, 
                min_value=Decimal('10.00'), 
                max_value=Decimal('99999.99')
            ),
            seller_sku=self.fake_gen.bothify(text='SKU-####-????', letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
            shown_status=self.fake_gen.random_element(self.shown_status)
        )

    def _get_unique_pairs(
        self,
        product_ids: list[int],
        seller_ids: list[int],
        count: int,
    ) -> list[tuple[int, int]]:
        max_pairs = len(product_ids) * len(seller_ids)

        if count > max_pairs:
            raise ValueError(
                f"Невозможно сгенерировать {count:,} уникальных записей. "
                f"Максимальное количество комбинаций: {max_pairs:,}"
            )

        pairs = set()

        while len(pairs) < count:
            product_id = self.fake_gen.random_element(product_ids)
            seller_id = self.fake_gen.random_element(seller_ids)

            pairs.add((product_id, seller_id))

        return list(pairs)

    def generate_batches(
            self, 
            product_ids: list[int], 
            seller_ids: list[int], 
            count: int, 
            batch_size: int = 16, 
            start_id: int = 1
        ) -> Iterator[list[ProductListing]]:
        """
        Генерация записей батчами
        """
        pairs = self._get_unique_pairs(product_ids, seller_ids, count)
        batch = []

        for offset, (product_id, seller_id) in enumerate(pairs):
            listing_id = start_id + offset
            batch.append(self.generate_row(listing_id, product_id, seller_id))

            if len(batch) >= batch_size:
                yield batch
                batch = []

        if batch:
            yield batch

    def generate_listings(
        self, 
        product_ids: list[int], 
        seller_ids: list[int], 
        count: int, 
        start_id: int = 1
    ) -> list[ProductListing]:
        """
        Генерация списка записей сразу
        """
        pairs = self._get_unique_pairs(product_ids, seller_ids, count)
        
        return [
            self.generate_row(
                listing_id=start_id + offset, 
                product_id=product_id, 
                seller_id=seller_id
            ) 
            for offset, (product_id, seller_id) in enumerate(pairs)
        ]

    def generate_to_csv(
        self,
        filename: str,
        product_ids: list[int],
        seller_ids: list[int],
        count: int,
        batch_size: int = 5_000,
        start_id: int = 1,
    ) -> None:
        """
        Генерирует ProductListing батчами и записывает их в CSV.
        """

        if count <= 0:
            raise ValueError(
                "Количество listings должно быть больше 0"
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
            "product_id",
            "seller_id",
            "price",
            "seller_sku",
            "shown_status",
        ]

        print("=" * 70)
        print("Starting ProductListing generation")
        print(f"Target listings: {count:,}")
        print(f"Products       : {len(product_ids):,}")
        print(f"Sellers        : {len(seller_ids):,}")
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
                    product_ids=product_ids,
                    seller_ids=seller_ids,
                    count=count,
                    batch_size=batch_size,
                    start_id=start_id,
                ),
                start=1,
            ):
                try:
                    for listing in batch:
                        writer.writerow(
                            listing.model_dump()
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
        print(f"Total listings: {total_written:,}")
        print(f"Output file   : {filename}")
        print("=" * 70)


if __name__ == '__main__':
    #=============================
    #SELLER GENERATOR
    #=============================

    sgen1 = SellerGenerator(seed=42)
    sgen2 = SellerGenerator(seed=42)
    sgen_batch = SellerGenerator(seed=42)

    res_sgen1 = sgen1.generate_sellers(count=10)
    res_sgen2 = sgen2.generate_sellers(count=10)
    sres_batch = sgen_batch.generate_batches(count=10, batch_size=3)
    sbatches = [seller for batch in sres_batch for seller in batch]

    sres_uid1 = [seller.user_id for seller in res_sgen1]
    sres_uid2 = [seller.user_id for seller in res_sgen2]

    #=============================
    #PRODUCT GENERATOR
    #=============================
    
    pgen1 = ProductGenerator(seed=42)
    pgen2 = ProductGenerator(seed=42)
    pgen_batch = ProductGenerator(seed=42)

    res_pgen1 = pgen1.generate_products(count=10)
    res_pgen2 = pgen2.generate_products(count=10)
    pres_batch = pgen_batch.generate_batches(count=10, batch_size=3, start_id=20)
    pbatches = [product for batch in pres_batch for product in batch]

    #=================================
    #PRODUCT LISTING GENERATOR
    #=================================

    prod_ids = [p.id for p in pbatches]
    sell_ids = [s.id for s in sbatches]

    plgen1 = ProductListingGenerator(seed=42)
    plgen2 = ProductListingGenerator(seed=42)
    plgen_batch = ProductListingGenerator(seed=42)

    res_plgen1 = plgen1.generate_listings(
        product_ids=prod_ids, 
        seller_ids=sell_ids, 
        count=10
    )

    res_plgen2 = plgen2.generate_listings(
        product_ids=prod_ids, 
        seller_ids=sell_ids, 
        count=10
    )

    res_plbatch = plgen_batch.generate_batches(
        product_ids=prod_ids, 
        seller_ids=sell_ids, 
        count=10,
        batch_size=3
    )

    batches = [listing for batch in res_plbatch for listing in batch]
    pairs1 = [(item.product_id, item.seller_id) for item in res_plgen1]
    pairs2 = [(item.product_id, item.seller_id) for item in res_plgen2]

    print(f"Пары ген 1: {pairs1}")
    print(f"Пары ген 2: {pairs2}")
    print(f"Генераторы выдают идентичные данные (seed работает)? {pairs1 == pairs2}")    