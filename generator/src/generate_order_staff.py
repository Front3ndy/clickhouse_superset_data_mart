import itertools
from collections.abc import Iterator
from collections import defaultdict
from decimal import Decimal

from faker import Faker
import csv 
import os

from models import Order, SellerOrder, OrderItem, ProductListing
from generate_seller import SellerGenerator


class OrderGenerator:
    """
    Генератор заказов.

    Один пользователь может иметь:
    - 0 заказов;
    - 1 заказ;
    - несколько заказов.

    Пользователь для каждого заказа выбирается случайно
    из переданного списка user_ids.
    """

    DEFAULT_BATCH_SIZE = 5_000

    def __init__(
        self,
        user_ids: list[int],
        locale: str = "en_US",
        seed: int | None = None,
    ):
        self.fake_gen = Faker(locale=locale)

        if seed is not None:
            self.fake_gen.seed_instance(seed)

        if not user_ids:
            raise ValueError(
                "user_ids не должен быть пустым"
            )

        self.user_ids = user_ids

    def generate_row(
        self,
        order_id: int,
        user_id: int,
    ) -> Order:
        return Order(
            id=order_id,
            user_id=user_id,
        )

    def generate_batches(
        self,
        count: int,
        batch_size: int = DEFAULT_BATCH_SIZE,
        start_order_id: int = 1,
    ) -> Iterator[list[Order]]:
        """
        Генерирует заданное количество заказов.

        Для каждого заказа случайно выбирается user_id.
        Один user_id может встретиться много раз.
        """

        if count <= 0:
            raise ValueError(
                "Количество заказов должно быть больше 0"
            )

        if batch_size <= 0:
            raise ValueError(
                "Размер batch должен быть больше 0"
            )

        batch = []

        for order_id in range(
            start_order_id,
            start_order_id + count,
        ):
            user_id = self.fake_gen.random_element(
                self.user_ids
            )

            batch.append(
                self.generate_row(
                    order_id=order_id,
                    user_id=user_id,
                )
            )

            if len(batch) >= batch_size:
                yield batch
                batch = []

        if batch:
            yield batch

    def generate_to_csv(self, filename: str, batch_size: int = 5000, start_order_id: int = 1, count: int = 150_000) -> None:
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
            "user_id",
            "total_amount",
            "created_at"
        ]

        print("=" * 70)
        print("Starting Order generation")
        print(f"Target orders: {count:,}")
        print(f"Batch size     : {batch_size:,}")
        print(f"Total batches  : {total_batches:,}")
        print(f"Output file    : {filename}")
        print("=" * 70)

        with open(
            os.path.join('/home/mint/develop/clickhouse_superset_data_mart/generated_data', filename),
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
                    count=count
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


class OrderItemGenerator:

    DEFAULT_BATCH_SIZE = 5000

    def __init__(self, product_listings: list[ProductListing], locale: str = 'en_US', seed: int | None = None):
        self.fake_gen = Faker(locale=locale)

        if seed is not None:
            self.fake_gen.seed_instance(seed)

        self.product_listings = product_listings

    def _generate_items_count(self) -> int:
        return self.fake_gen.random.choices(
            population=[1, 2, 3, 4, 5],
            weights=[40, 25, 15, 10, 10],
            k=1
        )[0]

    def _generate_quantity(self) -> int:
        return self.fake_gen.random.choices(
            population=[1, 2, 3, 4, 5],
            weights=[60, 20, 10, 7, 3],
            k=1
        )[0]           

    def generate_order(self, order: Order, order_item_id: int, seller_order_id: int) -> tuple[list[OrderItem], list[SellerOrder], Decimal, int, int]:
        items_count = self._generate_items_count()
        selected_listings = self.fake_gen.random.sample(
            self.product_listings,
            items_count
        )
        listings_by_seller: dict[int, list[ProductListing]] = (
            defaultdict(list)
        )

        for listing in selected_listings:
            listings_by_seller[listing.seller_id].append(
                listing
            )

        order_items: list[OrderItem] = []
        seller_orders: list[SellerOrder] = []

        current_item_id = order_item_id
        current_seller_order_id = seller_order_id        

        order_total = Decimal('0.00')

        for seller_id, listings in listings_by_seller.items():

            seller_order_items: list[tuple[
                ProductListing,
                int,
            ]] = []

            seller_order_amount = Decimal("0.00")

            for listing in listings:

                quantity = self._generate_quantity()

                # Цена НЕ генерируется.
                #
                # Она берётся непосредственно
                # из ProductListing.
                price_per_item = listing.price

                # Стоимость конкретной позиции.
                item_amount = (
                    price_per_item * quantity
                )

                seller_order_amount += item_amount

                seller_order_items.append(
                    (
                        listing,
                        quantity,
                    )
                )

            seller_order = SellerOrder(
                id=current_seller_order_id,
                order_id=order.id,
                seller_id=seller_id,
                subtotal_amount=seller_order_amount,
            )

            seller_orders.append(seller_order)

            for listing, quantity in seller_order_items:

                order_item = OrderItem(
                    id=current_item_id,
                    seller_order_id=current_seller_order_id,
                    listing_id=listing.id,
                    quantity=quantity,
                    price_per_item=listing.price,
                )

                order_items.append(order_item)

                current_item_id += 1

            order_total += seller_order_amount

            current_seller_order_id += 1

        return (
            order_items,
            seller_orders,
            order_total,
            current_item_id,
            current_seller_order_id,
        )

    def generate_batches(
        self,
        orders: list[Order],
        batch_size: int = DEFAULT_BATCH_SIZE,
        start_order_item_id: int = 1,
        start_seller_order_id: int = 1,
    ) -> Iterator[
        tuple[
            list[OrderItem],
            list[SellerOrder],
            dict[int, Decimal],
        ]
    ]:
        """
        Генерирует данные батчами.

        На вход:

            orders

        На выходе для каждого batch:

            (
                order_items,
                seller_orders,
                order_totals
            )

        order_totals имеет вид:

            {
                order_id: total_amount
            }

        Это понадобится для последующего обновления
        orders.csv.
        """

        if not orders:
            raise ValueError(
                "orders не должен быть пустым"
            )

        if batch_size <= 0:
            raise ValueError(
                "batch_size должен быть больше 0"
            )

        order_items_batch: list[OrderItem] = []
        seller_orders_batch: list[SellerOrder] = []

        order_totals: dict[int, Decimal] = {}

        current_order_item_id = start_order_item_id
        current_seller_order_id = start_seller_order_id

        for order in orders:

            (
                order_items,
                seller_orders,
                order_total,
                current_order_item_id,
                current_seller_order_id,
            ) = self.generate_order(
                order=order,
                order_item_id=current_order_item_id,
                seller_order_id=current_seller_order_id,
            )

            order_items_batch.extend(order_items)
            seller_orders_batch.extend(seller_orders)

            order_totals[order.id] = order_total

            if len(order_totals) >= batch_size:

                yield (
                    order_items_batch,
                    seller_orders_batch,
                    order_totals,
                )

                order_items_batch = []
                seller_orders_batch = []
                order_totals = {}


        if order_totals:

            yield (
                order_items_batch,
                seller_orders_batch,
                order_totals,
            )

    def generate_to_csv(
        self,
        orders: list[Order],
        order_items_filename: str = "order_items.csv",
        seller_orders_filename: str = "seller_orders.csv",
        batch_size: int = DEFAULT_BATCH_SIZE,
    ) -> dict[int, Decimal]:
        """
        Генерирует OrderItem + SellerOrder
        и сохраняет их в два CSV.

        Дополнительно возвращает словарь:

            {
                order_id: total_amount
            }

        Его можно использовать для обновления orders.csv.
        """

        if not orders:
            raise ValueError(
                "orders не должен быть пустым"
            )

        total_orders = len(orders)

        total_batches = (
            total_orders + batch_size - 1
        ) // batch_size

        total_order_items = 0
        total_seller_orders = 0
        total_processed_orders = 0

        all_order_totals: dict[int, Decimal] = {}

        order_item_fieldnames = [
            "id",
            "seller_order_id",
            "listing_id",
            "quantity",
            "price_per_item",
        ]

        seller_order_fieldnames = [
            "id",
            "order_id",
            "seller_id",
            "subtotal_amount",
        ]

        print("=" * 70)
        print("Starting OrderItem / SellerOrder generation")
        print(f"Orders         : {total_orders:,}")
        print(f"Batch size     : {batch_size:,}")
        print(f"Total batches  : {total_batches:,}")
        print(f"OrderItems CSV : {order_items_filename}")
        print(f"SellerOrders CSV: {seller_orders_filename}")
        print("=" * 70)


        with (
            open(
                order_items_filename,
                "w",
                newline="",
                encoding="utf-8",
            ) as order_items_file,
            open(
                seller_orders_filename,
                "w",
                newline="",
                encoding="utf-8",
            ) as seller_orders_file,
        ):

            order_item_writer = csv.DictWriter(
                order_items_file,
                fieldnames=order_item_fieldnames,
            )

            seller_order_writer = csv.DictWriter(
                seller_orders_file,
                fieldnames=seller_order_fieldnames,
            )

            order_item_writer.writeheader()
            seller_order_writer.writeheader()

            for batch_number, (
                order_items,
                seller_orders,
                order_totals,
            ) in enumerate(
                self.generate_batches(
                    orders=orders,
                    batch_size=batch_size,
                ),
                start=1,
            ):

                for item in order_items:
                    order_item_writer.writerow(
                        item.model_dump()
                    )

                for seller_order in seller_orders:
                    seller_order_writer.writerow(
                        seller_order.model_dump()
                    )

                order_items_file.flush()
                seller_orders_file.flush()


                all_order_totals.update(
                    order_totals
                )

                batch_orders = len(order_totals)

                total_processed_orders += batch_orders
                total_order_items += len(order_items)
                total_seller_orders += len(seller_orders)

                progress = (
                    total_processed_orders
                    / total_orders
                    * 100
                )

                print(
                    f"[OK] "
                    f"Batch "
                    f"{batch_number}/{total_batches} | "
                    f"Orders: "
                    f"{total_processed_orders:,}/"
                    f"{total_orders:,} "
                    f"({progress:.1f}%) | "
                    f"OrderItems: "
                    f"+{len(order_items):,} "
                    f"(total {total_order_items:,}) | "
                    f"SellerOrders: "
                    f"+{len(seller_orders):,} "
                    f"(total {total_seller_orders:,}) | "
                    f"Status: saved"
                )

        print("=" * 70)
        print("Generation completed")
        print(f"Orders processed : {total_processed_orders:,}")
        print(f"OrderItems       : {total_order_items:,}")
        print(f"SellerOrders     : {total_seller_orders:,}")
        print("=" * 70)

        return all_order_totals


if __name__ == '__main__':
    sel_gen = SellerGenerator(seed=42)
    or_gen = OrderGenerator(seed=42)
    rs = sel_gen.generate_row(seller_id=1)
    ro = or_gen.generate_row(order_id=1)

    print(rs.user_id)
    print(ro.user_id)