TABLES_CONFIG = {

    'dim_user': {
        'file': 'generated_data/users.csv',
        'columns': ['id', 'username', 'email', 'phone_number', 'is_verified', 'bank_account', 'rating', 'password_hash', 'created_at', 'wallet'],
        'transform_sql': """
            insert into dwh.dim_user (
                id,
                username,
                email,
                phone_number,
                is_verified,
                bank_account,
                rating,
                password_hash,
                created_at,
                wallet
            )
            select
                toInt64OrZero(id),
                username,
                email,
                phone_number,
                toBool(is_verified),
                bank_account,
                toFloat32OrZero(rating),
                password_hash,
                parseDateTimeBestEffortOrNull(created_at),
                wallet
            from dwh.dim_user_staging
        """
    },

    'dim_seller': {
        'file': 'generated_data/sellers.csv',
        'columns': ['id', 'user_id', 'seller_name', 'legal_name', 'registered_address', 'registration_number', 'registration_country', 'verification_status', 'rating'],
        'transform_sql': """
            insert into dwh.dim_seller (
                id,
                user_id,
                seller_name,
                legal_name,
                registered_address,
                registration_number,
                registration_country,
                verification_status,
                rating
            )
            select
                toInt64OrZero(id),
                toInt64OrZero(user_id),
                seller_name,
                legal_name,
                registered_address,
                registration_number,
                registration_country,
                verification_status,
                toFloat32OrZero(rating)         
            from dwh.dim_seller_staging
        """
    },

    'dim_product': {
        'file': 'generated_data/products.csv',
        'columns': ['id', 'title', 'description', 'brand', 'manufacturer_sku'],
        'transform_sql': """
            insert into dwh.dim_product (
                id,
                title,
                description,
                brand,
                manufacturer_sku
            )
            select
                toInt64OrZero(id),
                title,
                description,
                brand,
                manufacturer_sku
            from dwh.dim_product_staging
        """
    },  

    'dim_product_listing': {
        'file': 'generated_data/product_listings.csv',
        'columns': ['id', 'product_id', 'seller_id', 'price', 'seller_sku', 'shown_status'],
        'transform_sql': """
            insert into dwh.dim_product_listing (
                id,
                product_id,
                seller_id,
                price,
                seller_sku,
                shown_status
            )
            select
                toInt64OrZero(id),
                toInt64OrZero(product_id),
                toInt64OrZero(seller_id),
                toDecimal64OrZero(price, 2),
                seller_sku,
                shown_status
            from dwh.dim_product_listing_staging
        """
    },

    'fact_order': {
        'file': 'generated_data/orders.csv',
        'columns': ['id', 'user_id', 'total_amount', 'created_at'],
        'transform_sql': """
            insert into dwh.fact_order (
                id,
                user_id,
                total_amount,
                created_at
            )
            select
                toInt64OrZero(id),
                toInt64OrZero(user_id),
                toDecimal64OrZero(total_amount, 2),
                parseDateTime64BestEffortOrZero(created_at, 3, 'UTC')
            from dwh.fact_order_staging
        """
    },

    'fact_seller_order': {
        'file': 'generated_data/seller_orders.csv',
        'columns': ['id', 'order_id', 'seller_id', 'subtotal_amount'],
        'transform_sql': """
            insert into dwh.fact_seller_order (
                id,
                order_id,
                seller_id,
                subtotal_amount
            )
            select
                toInt64OrZero(id),
                toInt64OrZero(order_id),
                toInt64OrZero(seller_id),
                toDecimal64OrZero(subtotal_amount, 2)
            from dwh.fact_seller_order_staging
        """
    },

    'fact_order_item': {
        'file': 'generated_data/order_items.csv',
        'columns': ['id', 'seller_order_id', 'listing_id', 'quantity', 'price_per_item'],
        'transform_sql': """
            insert into dwh.fact_order_item (
                id,
                seller_order_id,
                listing_id,
                quantity,
                price_per_item
            )
            select
                toInt64OrZero(id),
                toInt64OrZero(seller_order_id),
                toInt64OrZero(listing_id),
                toInt64OrZero(quantity),
                toDecimal64OrZero(price_per_item, 2)
            from dwh.fact_order_item_staging
        """
    },

}