import pandas as pd
import numpy as np

#task 7
df = pd.read_csv('orders.csv')

df1 = pd.DataFrame({
    'client_clean': df['client'].str.strip().str.title(),
    'city_clean': df['city'].str.strip().str.title(),
    'category_clean': df['category'].str.strip().str.lower(),
    'product_clean': df['product'].str.strip().str.upper(),
    'revenue': (df['qty'] * df['price'] * (1 - df['discount'])).round(2)
})

print(f"\n1\n")
print(f"\n{df1}\n")

#task 8
df2 = df1.copy()
df2['order_date'] = df['order_date'] 
df2['revenue_rank'] = df2['revenue'].rank(method='dense', ascending=False)

df2 = df2.sort_values(
    by=['revenue', 'order_date'], 
    ascending=[False, True]
)

print(f"\n2\n")
print(f"\n{df2}\n")

#task 9
df3 = df2.copy()

df3['order_date'] = pd.to_datetime(df3['order_date'])
df3['order_year'] = df3['order_date'].dt.year
df3['order_month'] = df3['order_date'].dt.month
df3['order_quarter'] = df3['order_date'].dt.quarter
df3['order_weekday'] = df3['order_date'].dt.day_name()
df3['is_weekend'] = df3['order_date'].dt.day_of_week >= 5
df3['delivery_days'] = df['delivery_days'] 
df3['delivery_date'] = df3['order_date'] + pd.to_timedelta(df3['delivery_days'], unit='D')
df3['days_to_month_end'] = (df3['order_date'] + pd.offsets.MonthEnd(0) - df3['order_date']).dt.days

print(f"\n3\n")
print(df3[['order_date', 'order_year', 'order_month', 'order_quarter', 'order_weekday', 'is_weekend', 'delivery_date', 'days_to_month_end']].head())

#task 10
df4 = df3.copy()

cols_to_check = ['client_clean', 'order_date', 'product_clean']
df4['duplicate_group_flag'] = df4.duplicated(subset=cols_to_check, keep=False)

df4 = df4.sort_values(by='revenue', ascending=False)
df4 = df4.drop_duplicates(subset=cols_to_check, keep='first')

df4['order_id'] = df['order_id']
df4 = df4.sort_values(by='order_id').reset_index(drop=True)

print(f"\n4\n")
print(df4)

#task 11
df5 = df4.copy()

df5['status'] = df['status']
df5['promo_code'] = df['promo_code']

bins = [0, 1000, 5000, 20000, np.inf]
labels = ['low', 'medium', 'high', 'vip']

df5['revenue_segment'] = pd.cut(
    df5['revenue'], 
    bins=bins, 
    labels=labels, 
    right=False,
    include_lowest=True 
)

status_map = {
    'new': 'новый',
    'paid': 'оплачен',
    'shipped': 'отправлен',
    'cancelled': 'отменён',
    'returned': 'возврат'
}

df5['status_ru'] = df5['status'].map(status_map)
df5['promo_used'] = df5['promo_code'] != 'NO_PROMO'

print(f"\n5\n")
print(df5[['revenue', 'revenue_segment', 'status', 'status_ru', 'promo_code', 'promo_used']].head())

#task 12
df6 = df5.copy()

df6['manager'] = df['manager']
df6['delivery_days'] = df['delivery_days']

conditions = [
    df6['status'].isin(['cancelled', 'returned']),           # Условие 1
    (df6['revenue'] >= 20000) & (df6['delivery_days'] <= 3), # Условие 2
    df6['revenue'] >= 5000                                   # Условие 3
]
choices = ['archive', 'A', 'B']

df6['priority'] = np.select(conditions, choices, default='C')

df6['manager_email'] = (
    df6['manager']
    .str.lower()
    .str.replace(' ', '.', regex=False) + '@shop.ru'
)

df6['final_comment'] = (
    df6['client_clean'] + ': ' + 
    df6['priority'].astype(str) + ', ' + 
    df6['revenue_segment'].astype(str)
)

df6.to_csv('orders_final.csv', index=False)

print(f"\n6\n")
print(df6[['status', 'revenue', 'delivery_days', 'priority', 'manager', 'manager_email', 'final_comment']].head())