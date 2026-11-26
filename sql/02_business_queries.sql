USE olist_bi;

-- 1. Monthly delivered revenue (item price + freight)
WITH delivered AS (
 SELECT o.order_id, DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m') AS month,
        SUM(oi.price + oi.freight_value) AS order_revenue
 FROM orders o JOIN order_items oi ON o.order_id=oi.order_id
 WHERE o.order_status='delivered'
 GROUP BY o.order_id, DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m')
)
SELECT month, ROUND(SUM(order_revenue),2) revenue, COUNT(*) delivered_orders,
       ROUND(SUM(order_revenue)/COUNT(*),2) aov
FROM delivered GROUP BY month ORDER BY month;

-- 2. Top categories by item + freight revenue
SELECT COALESCE(ct.product_category_name_english,p.product_category_name,'Unknown') category,
       ROUND(SUM(oi.price+oi.freight_value),2) revenue,
       COUNT(*) item_rows
FROM order_items oi JOIN orders o ON o.order_id=oi.order_id
JOIN products p ON p.product_id=oi.product_id
LEFT JOIN category_translation ct ON ct.product_category_name=p.product_category_name
WHERE o.order_status='delivered'
GROUP BY category ORDER BY revenue DESC LIMIT 15;

-- 3. States contributing the most delivered orders
SELECT c.customer_state, COUNT(DISTINCT o.order_id) delivered_orders
FROM orders o JOIN customers c ON c.customer_id=o.customer_id
WHERE o.order_status='delivered'
GROUP BY c.customer_state ORDER BY delivered_orders DESC;

-- 4. Average order value
WITH order_values AS (
 SELECT o.order_id, SUM(oi.price+oi.freight_value) order_value
 FROM orders o JOIN order_items oi ON oi.order_id=o.order_id
 WHERE o.order_status='delivered' GROUP BY o.order_id
)
SELECT ROUND(AVG(order_value),2) average_order_value FROM order_values;

-- 5. Top 10 sellers by item revenue
SELECT s.seller_id, s.seller_state, ROUND(SUM(oi.price),2) item_revenue,
       COUNT(DISTINCT oi.order_id) orders_served
FROM sellers s JOIN order_items oi ON oi.seller_id=s.seller_id
JOIN orders o ON o.order_id=oi.order_id
WHERE o.order_status='delivered'
GROUP BY s.seller_id,s.seller_state ORDER BY item_revenue DESC LIMIT 10;

-- 6. Cancellation rate (all orders as denominator)
SELECT ROUND(100.0*SUM(order_status='canceled')/COUNT(*),2) cancellation_pct
FROM orders;

-- 7. On-time delivery percentage; exclude missing delivery/estimate dates from denominator
SELECT ROUND(100.0*SUM(order_delivered_customer_date<=order_estimated_delivery_date)/
       NULLIF(SUM(order_delivered_customer_date IS NOT NULL AND order_estimated_delivery_date IS NOT NULL),0),2)
       on_time_delivery_pct
FROM orders WHERE order_status='delivered';

-- 8. Repeat purchase rate using customer_unique_id
WITH customer_orders AS (
 SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) order_count
 FROM orders o JOIN customers c ON c.customer_id=o.customer_id
 WHERE o.order_status='delivered' GROUP BY c.customer_unique_id
)
SELECT ROUND(100.0*SUM(order_count>=2)/COUNT(*),2) repeat_customer_pct
FROM customer_orders;

-- 9. Average review score by product category
SELECT COALESCE(ct.product_category_name_english,p.product_category_name,'Unknown') category,
       ROUND(AVG(r.review_score),2) avg_review, COUNT(DISTINCT r.order_id) reviewed_orders
FROM reviews r JOIN order_items oi ON oi.order_id=r.order_id
JOIN products p ON p.product_id=oi.product_id
LEFT JOIN category_translation ct ON ct.product_category_name=p.product_category_name
GROUP BY category ORDER BY avg_review DESC;

-- 10. Month-over-month revenue change using LAG
WITH monthly AS (
 SELECT DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m') month,
        SUM(oi.price+oi.freight_value) revenue
 FROM orders o JOIN order_items oi ON oi.order_id=o.order_id
 WHERE o.order_status='delivered'
 GROUP BY DATE_FORMAT(o.order_purchase_timestamp,'%Y-%m')
), compared AS (
 SELECT month,revenue,LAG(revenue) OVER(ORDER BY month) prior_month
 FROM monthly
)
SELECT month,ROUND(revenue,2) revenue,ROUND(prior_month,2) prior_month_revenue,
       ROUND(100*(revenue-prior_month)/NULLIF(prior_month,0),2) mom_pct
FROM compared ORDER BY month;

-- 11. Revenue ranking of categories (RANK)
WITH cat AS (
 SELECT p.product_category_name, SUM(oi.price+oi.freight_value) revenue
 FROM order_items oi JOIN orders o ON o.order_id=oi.order_id
 JOIN products p ON p.product_id=oi.product_id
 WHERE o.order_status='delivered' GROUP BY p.product_category_name
)
SELECT product_category_name,ROUND(revenue,2) revenue,
       RANK() OVER(ORDER BY revenue DESC) revenue_rank,
       DENSE_RANK() OVER(ORDER BY revenue DESC) dense_revenue_rank
FROM cat;

-- 12. Customer lifetime delivered order count (ROW_NUMBER)
WITH ranked AS (
 SELECT c.customer_unique_id,o.order_id,o.order_purchase_timestamp,
        ROW_NUMBER() OVER(PARTITION BY c.customer_unique_id ORDER BY o.order_purchase_timestamp) purchase_number
 FROM orders o JOIN customers c ON c.customer_id=o.customer_id
 WHERE o.order_status='delivered'
)
SELECT * FROM ranked WHERE purchase_number<=3 ORDER BY customer_unique_id,purchase_number;

-- 13. Orders by status (CASE WHEN)
SELECT CASE WHEN order_status='delivered' THEN 'Completed'
            WHEN order_status='canceled' THEN 'Cancelled'
            ELSE 'Other / In progress' END status_group,
       COUNT(*) orders
FROM orders GROUP BY status_group;

-- 14. Payment method mix
SELECT payment_type,COUNT(*) payment_records,ROUND(SUM(payment_value),2) payment_value
FROM payments GROUP BY payment_type ORDER BY payment_value DESC;

-- 15. Installment distribution
SELECT payment_installments,COUNT(*) payment_records,ROUND(AVG(payment_value),2) avg_payment
FROM payments GROUP BY payment_installments ORDER BY payment_installments;

-- 16. Delivery duration by customer state
SELECT c.customer_state,
       ROUND(AVG(TIMESTAMPDIFF(HOUR,o.order_purchase_timestamp,o.order_delivered_customer_date)/24),1) avg_delivery_days,
       COUNT(*) delivered_orders
FROM orders o JOIN customers c ON c.customer_id=o.customer_id
WHERE o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state ORDER BY avg_delivery_days;

-- 17. Review score distribution
SELECT review_score,COUNT(DISTINCT order_id) reviewed_orders
FROM reviews GROUP BY review_score ORDER BY review_score;

-- 18. Categories with above-average revenue (HAVING)
SELECT p.product_category_name,SUM(oi.price+oi.freight_value) revenue
FROM order_items oi JOIN products p ON p.product_id=oi.product_id
JOIN orders o ON o.order_id=oi.order_id
WHERE o.order_status='delivered'
GROUP BY p.product_category_name
HAVING SUM(oi.price+oi.freight_value) >
 (SELECT AVG(category_revenue) FROM (
   SELECT SUM(oi2.price+oi2.freight_value) category_revenue
   FROM order_items oi2 JOIN orders o2 ON o2.order_id=oi2.order_id
   JOIN products p2 ON p2.product_id=oi2.product_id
   WHERE o2.order_status='delivered' GROUP BY p2.product_category_name
 ) x)
ORDER BY revenue DESC;

-- 19. Customers with 2+ delivered orders
SELECT c.customer_unique_id,COUNT(DISTINCT o.order_id) delivered_orders
FROM customers c JOIN orders o ON o.customer_id=c.customer_id
WHERE o.order_status='delivered'
GROUP BY c.customer_unique_id HAVING COUNT(DISTINCT o.order_id)>=2
ORDER BY delivered_orders DESC;

-- 20. Monthly order volume by status (date analysis)
SELECT DATE_FORMAT(order_purchase_timestamp,'%Y-%m') month,order_status,COUNT(*) orders
FROM orders GROUP BY month,order_status ORDER BY month,order_status;
