import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

os.makedirs('charts', exist_ok=True)

# Load the cleaned data from Lab 14 (parse_dates keeps order_date as datetime).
df = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])

BLUE = '#1f4e79'    # highlight colour
GREY = '#9db4c8'    # supporting colour


def money(x, pos=None):
    return f'${x:,.0f}'



# Exercise 1 | Q1: Which region drives the most revenue?

by_region = (
    df.groupby('region')['revenue'].sum().reset_index()
    .sort_values('revenue', ascending=False)
)
# Note: groupby skips the 108 rows with no region, so these totals cover 4,587 of 4,695 orders.

fig, ax = plt.subplots(figsize=(8, 5))
colors = [BLUE] + [GREY] * (len(by_region) - 1)  # darkest bar = top region
bars = ax.bar(by_region['region'], by_region['revenue'], color=colors)
ax.bar_label(bars, labels=[money(v) for v in by_region['revenue']], padding=3)
ax.set_title('Total Revenue by Region')
ax.set_xlabel('Region')
ax.set_ylabel('Total Revenue ($)')
ax.yaxis.set_major_formatter(plt.FuncFormatter(money))
ax.set_ylim(0, by_region['revenue'].max() * 1.12)
fig.tight_layout()
fig.savefig('charts/q1_revenue_by_region.png', dpi=150)
plt.close(fig)

top = by_region.iloc[0]
print(f"Q1: top region is {top['region']} with {money(top['revenue'])}")
# Q1 finding: South is the top region, with $610,185.68 in total revenue.


# Exercise 2 | Q2: How does revenue change through the year?

df['month'] = df['order_date'].dt.month
monthly = df.dropna(subset=['month']).groupby('month')['revenue'].sum()
# Note: the 65 rows whose date could not be parsed (NaT) have no month and are left out.

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(monthly.index, monthly.values, marker='o', color=BLUE, linewidth=2)
ax.axhline(monthly.mean(), color='grey', linestyle='--', linewidth=1,
           label=f'Monthly average ({money(monthly.mean())})')
ax.set_xticks(range(1, 13))
ax.set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
ax.set_title('Monthly Revenue Trend, 2025')
ax.set_xlabel('Month')
ax.set_ylabel('Total Revenue ($)')
ax.yaxis.set_major_formatter(plt.FuncFormatter(money))
ax.legend()
fig.tight_layout()
fig.savefig('charts/q2_monthly_trend.png', dpi=150)
plt.close(fig)

peak_month = monthly.idxmax()
pct_above = (monthly.max() / monthly.mean() - 1) * 100
print(f"Q2: peak month is {peak_month} at {money(monthly.max())}, {pct_above:.1f}% above average")
# Q2 finding: December is the peak month at $200,429, about 25.9% above the monthly average.

# ===============================================================
# Exercise 3 + 5 | Q3: How big is a typical order? (Seaborn version)
# ===============================================================
fig, ax = plt.subplots(figsize=(8, 5))
sns.histplot(data=df, x='revenue', bins=20, color=BLUE, ax=ax)
ax.set_title('Distribution of Order Size (Revenue per Order)')
ax.set_xlabel('Order Revenue ($)')
ax.set_ylabel('Number of Orders')
fig.tight_layout()
fig.savefig('charts/q3_order_distribution.png', dpi=150)
plt.close(fig)

print('Q3: median order =', round(df['revenue'].median(), 2),
      '| mean order =', round(df['revenue'].mean(), 2))
# Q3 finding: the distribution is strongly right-skewed (median $145.00, mean $412.76), so a
# few very large orders pull the mean up and the median is the better measure of a typical order.

# Exercise 5 (Seaborn): Q3 above uses sns.histplot instead of plt.hist. The difference I
# observed is the amount of code: Seaborn takes the DataFrame and column name directly and
# styles the bars with clean edges and a light grid automatically, while matplotlib needs
# separate calls to pull out the column and to set the styling by hand.


# Exercise 4 | Q4: Which product categories bring in the most revenue?

by_cat = df.groupby('product_category')['revenue'].sum().sort_values()

# Chart choice: a horizontal bar chart. The question compares one amount across eight
# categories with long names, and horizontal bars keep the labels readable and make the
# ranking easy to compare. A pie chart would be harder to read with eight slices.
fig, ax = plt.subplots(figsize=(9, 5.5))
colors = [GREY] * (len(by_cat) - 1) + [BLUE]
bars = ax.barh(by_cat.index, by_cat.values, color=colors)
ax.bar_label(bars, labels=[money(v) for v in by_cat.values], padding=3)
ax.set_title('Total Revenue by Product Category')
ax.set_xlabel('Total Revenue ($)')
ax.set_ylabel('Product Category')
ax.xaxis.set_major_formatter(plt.FuncFormatter(money))
ax.set_xlim(0, by_cat.max() * 1.15)
fig.tight_layout()
fig.savefig('charts/q4_custom.png', dpi=150)
plt.close(fig)

share = by_cat.iloc[-2:].sum() / by_cat.sum() * 100
print(f"Q4: top category is {by_cat.index[-1]} at {money(by_cat.iloc[-1])}; "
      f"top two categories are {share:.1f}% of revenue")
# Q4 business question: a manager deciding where to focus stock and marketing wants to know
# which categories carry the business. Electronics and Furniture are the clear leaders.


# Exercise 6 | Multiple aggregations

summary = df.groupby('region').agg(
    total_revenue=('revenue', 'sum'),
    order_count=('order_id', 'count'),
).reset_index()
summary['avg_order_value'] = (summary['total_revenue'] / summary['order_count']).round(2)
print(summary)
# Most orders: South (1,465 orders).
# Highest average order value: North ($459.07 per order), even though South has more orders
# and more total revenue. South wins on volume, North wins on order size.


#REFLECTION

#1. Ten-second test: Q1, Q2 and Q4 pass, because the key bar or point stands out and each has a clear title and labels. Q3 is the weakest: the message (most orders are small) depends on reading the skew, so adding the median as a line on the chart would make the finding clearer.

#2. Findings as numbers with context:
#Q1: South drove $610,186 in revenue, about 32.1% of the regional total of $1,898,453 and nearly double East ($309,999).
#Q2: December drove $200,429, which is 25.9% above the average month ($159,228).
#Q3: The median order was $145, far below the $412.76 mean, because a few very large orders pull the mean up.

#3. What felt unclear was deciding how to handle the missing data. 108 rows have no region and 65 have no usable date, so the region and monthly charts leave them out. I was not sure whether to fill or flag them, and I would want to know why they are missing before deciding. The capstone will need a clear note about this.
