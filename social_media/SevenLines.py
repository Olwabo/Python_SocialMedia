import requests
import pandas as pd
from datetime import datetime
import os
import matplotlib.pyplot as plt
import seaborn as sns 

pd.set_option('display.max_colwidth', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# -------------------- ADD ELON MUSK DATA --------------------
# Fetch Elon Musk posts
data_musk = requests.get(
    'https://www.reddit.com/search.json?q=Elon+Musk&limit=100',
    headers={'User-agent':'Mozilla/5.0'}
).json()

# Create a dataset for Elon Musk data
columns_musk = [{
    'title': p['data']['title'],
    'votes': p['data']['score'],
    'author': p['data']['author'],
    'comments': p['data']['num_comments'],
    'date': datetime.fromtimestamp(p['data']['created_utc']).strftime("%Y-%m-%d %H:%M:%S"),
    'person': 'Elon Musk'
} for p in data_musk['data']['children']]

df_musk = pd.DataFrame(columns_musk)
#print(df_musk.columns)
#print(df_musk.head())

# -------------------- ADD DONALD TRUMP DATA --------------------
# Fetch Donald Trump posts
data_trump = requests.get(
    'https://www.reddit.com/search.json?q=Donald+Trump&limit=100',
    headers={'User-agent':'Mozilla/5.0'}
).json()

# Create a dataset for Donald Trump data
columns_trump = [{
    'title': p['data']['title'],
    'votes': p['data']['score'],
    'author': p['data']['author'],
    'comments': p['data']['num_comments'],
    'date': datetime.fromtimestamp(p['data']['created_utc']).strftime("%Y-%m-%d %H:%M:%S"),
    'person': 'Donald Trump'      # NEW column to tell them apart
} for p in data_trump['data']['children']]

df_trump = pd.DataFrame(columns_trump)
#print(df_trump.columns)
#print(df_trump.head)

# Combine both into one DataFrame
df_combined = pd.concat([df_musk, df_trump], ignore_index=True)

print("\nCombined Elon Musk + Donald Trump Data:")
print(df_combined)

print('\n')

# ============================================================
#             SAVING DATA
# ============================================================

# -------------------- SAVE IN MULTIPLE FORMATS --------------------
os.makedirs("reddit_data", exist_ok=True)

# Save in all formats
df_combined.to_csv("reddit_data/reddit_combined.csv", index=False)
df_combined.to_excel("reddit_data/reddit_combined.xlsx", index=False)
df_combined.to_json("reddit_data/reddit_combined.json", orient='records', date_format='iso')
df_combined.to_xml("reddit_data/reddit_combined.xml", index=False)

dataframe_csv = pd.read_csv("reddit_data/reddit_combined.csv")
dataframe_excel = pd.read_excel("reddit_data/reddit_combined.xlsx")
dataframe_json = pd.read_json("reddit_data/reddit_combined.json")
dataframe_xml = pd.read_xml("reddit_data/reddit_combined.xml")

dataframes = [df_combined, dataframe_csv, dataframe_excel, dataframe_json, dataframe_xml]

# -------------------- USER CHOOSES FILE FORMAT --------------------

print("\nChoose the format of your choice to load the data for analysis:")
print("0 = CLOUD\n1 = CSV\n2 = EXCEL\n3 = JSON\n4 = XML")
file_choice = int(input("Enter number (0-4): "))

#Create a active data frame

active_dataframe = dataframes[file_choice]

cor = active_dataframe.select_dtypes(include=['number']).corr()
print(cor)

sns.heatmap(cor, annot=True, cmap='coolwarm')
plt.title(f'Correlation Matrix for {df_combined} ')
plt.show()

votes = active_dataframe['votes']
comments = active_dataframe['comments']
total_votes = votes.sum()
total_comments = comments.sum()
labels = ['votes', 'comments']
comparison = [total_votes, total_comments]
plt.pie(comparison, labels=labels, autopct='%1.1f%%', startangle=90)
plt.title('COMPARISON OF VOTES AND COMMENTS')
plt.axis('equal')
plt.show()


# ============================================================
#   LINE GRAPH — VOTES IN FIRST 24 HOURS (TOP 5 FOR EACH)
# ============================================================

# Ensure date is datetime
active_dataframe['date'] = pd.to_datetime(active_dataframe['date'])

# Top 5 Elon Musk posts
top5_musk = active_dataframe[active_dataframe['person'] == "Elon Musk"] \
                .sort_values(by='votes', ascending=False).head(5)

# Top 5 Donald Trump posts
top5_trump = active_dataframe[active_dataframe['person'] == "Donald Trump"] \
                .sort_values(by='votes', ascending=False).head(5)

plt.figure(figsize=(10,5))

# ---- Elon Line ----
plt.plot(top5_musk['date'], top5_musk['votes'], marker='o', label='Elon Musk')

# Add labels on points
for i in range(len(top5_musk)):
    plt.text(top5_musk['date'].iloc[i], top5_musk['votes'].iloc[i], "Musk", fontsize=8)

# ---- Trump Line ----
plt.plot(top5_trump['date'], top5_trump['votes'], marker='o', label='Donald Trump')

# Add labels on points
for i in range(len(top5_trump)):
    plt.text(top5_trump['date'].iloc[i], top5_trump['votes'].iloc[i], "Trump", fontsize=8)

plt.title("Votes in First 24 Hours (Top 5 Posts Each)")
plt.xlabel("Post Date")
plt.ylabel("Votes in First 24 Hours")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# ============================================================
#   LINE GRAPH — TOP 5 AUTHORS (MOST VOTES)
# ============================================================

# Convert date column to datetime
active_dataframe['date'] = pd.to_datetime(active_dataframe['date'])

# GROUP by author and sum their votes independently for each person
authors_musk = (
    active_dataframe[active_dataframe['person'] == "Elon Musk"]
    .groupby(['author', 'date'])['votes']
    .sum()
    .reset_index()
    .sort_values(by='votes', ascending=False)
    .head(5)
)

authors_trump = (
    active_dataframe[active_dataframe['person'] == "Donald Trump"]
    .groupby(['author', 'date'])['votes']
    .sum()
    .reset_index()
    .sort_values(by='votes', ascending=False)
    .head(5)
)

plt.figure(figsize=(10,5))

# ---- ELON MUSK AUTHOR LINE ----
plt.plot(authors_musk['date'], authors_musk['votes'], marker='o', label='Elon Musk (Top Authors)')
for i in range(len(authors_musk)):
    plt.text(authors_musk['date'].iloc[i], authors_musk['votes'].iloc[i], authors_musk['author'].iloc[i], fontsize=7)

# ---- DONALD TRUMP AUTHOR LINE ----
plt.plot(authors_trump['date'], authors_trump['votes'], marker='o', label='Donald Trump (Top Authors)')
for i in range(len(authors_trump)):
    plt.text(authors_trump['date'].iloc[i], authors_trump['votes'].iloc[i], authors_trump['author'].iloc[i], fontsize=7)

plt.title("Top 5 Authors With Most Votes")
plt.xlabel("Post Date")
plt.ylabel("Total Votes")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# ============================================================
#   LINE GRAPH — TOP 5 MONTHS BY VOTES (MOST VOTES)
# ============================================================

# Convert date to datetime if not already
active_dataframe['date'] = pd.to_datetime(active_dataframe['date'])

# Add a month column
active_dataframe['month'] = active_dataframe['date'].dt.to_period('M').astype(str)

# ---- ELON MUSK ----
musk_months = (
    active_dataframe[active_dataframe['person'] == "Elon Musk"]
    .groupby(['month'])['votes']
    .sum()
    .reset_index()
    .sort_values(by='votes', ascending=False)
    .head(5)
)

# ---- DONALD TRUMP ----
trump_months = (
    active_dataframe[active_dataframe['person'] == "Donald Trump"]
    .groupby(['month'])['votes']
    .sum()
    .reset_index()
    .sort_values(by='votes', ascending=False)
    .head(5)
)

plt.figure(figsize=(10,5))

# Plot Musk line
plt.plot(musk_months['month'], musk_months['votes'], marker='o', label='Elon Musk (Top Months)')
for i in range(len(musk_months)):
    plt.text(musk_months['month'].iloc[i], musk_months['votes'].iloc[i], musk_months['month'].iloc[i], fontsize=7)

# Plot Trump line
plt.plot(trump_months['month'], trump_months['votes'], marker='o', label='Donald Trump (Top Months)')
for i in range(len(trump_months)):
    plt.text(trump_months['month'].iloc[i], trump_months['votes'].iloc[i], trump_months['month'].iloc[i], fontsize=7)

plt.title("Top 5 Months by Total Votes (Elon Musk vs Donald Trump)")
plt.xlabel("Month")
plt.ylabel("Total Votes")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# ============================================================
#   LINE GRAPH — TOP 5 MONTHS BY COMMENTS
# ============================================================

# Convert date column (in case it is not datetime)
active_dataframe['date'] = pd.to_datetime(active_dataframe['date'])

# Add month column (YYYY-MM)
active_dataframe['month'] = active_dataframe['date'].dt.to_period('M').astype(str)

# ---- ELON MUSK ----
musk_comments = (
    active_dataframe[active_dataframe['person'] == "Elon Musk"]
    .groupby(['month'])['comments']
    .sum()
    .reset_index()
    .sort_values(by='comments', ascending=False)
    .head(5)
)

# ---- DONALD TRUMP ----
trump_comments = (
    active_dataframe[active_dataframe['person'] == "Donald Trump"]
    .groupby(['month'])['comments']
    .sum()
    .reset_index()
    .sort_values(by='comments', ascending=False)
    .head(5)
)

plt.figure(figsize=(10,5))

# Plot Musk line
plt.plot(musk_comments['month'], musk_comments['comments'], marker='o', label='Elon Musk (Top Months)')
for i in range(len(musk_comments)):
    plt.text(musk_comments['month'].iloc[i], musk_comments['comments'].iloc[i],
             musk_comments['month'].iloc[i], fontsize=7)

# Plot Trump line
plt.plot(trump_comments['month'], trump_comments['comments'], marker='o', label='Donald Trump (Top Months)')
for i in range(len(trump_comments)):
    plt.text(trump_comments['month'].iloc[i], trump_comments['comments'].iloc[i],
             trump_comments['month'].iloc[i], fontsize=7)

plt.title("Top 5 Months by Total Comments (Elon Musk vs Donald Trump)")
plt.xlabel("Month")
plt.ylabel("Total Comments")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# ============================================================
#   BAR GRAPH — STATISTICAL SUMMARY (ELON MUSK)
# ============================================================

# Filter only Elon Musk
musk_df = active_dataframe[active_dataframe['person'] == "Elon Musk"]

# Calculate summary statistics
musk_stats = {
    "Mean Votes": musk_df['votes'].mean(),
    "Median Votes": musk_df['votes'].median(),
    "Max Votes": musk_df['votes'].max(),
    "Mean Comments": musk_df['comments'].mean(),
    "Median Comments": musk_df['comments'].median(),
    "Max Comments": musk_df['comments'].max()
}

# Convert to DataFrame for plotting
musk_stats_df = pd.DataFrame(list(musk_stats.items()), columns=['Metric', 'Value'])

plt.figure(figsize=(10,5))
plt.bar(musk_stats_df['Metric'], musk_stats_df['Value'])
plt.title("Statistical Summary — Elon Musk Posts")
plt.xlabel("Metrics")
plt.ylabel("Values")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# ============================================================
#   BAR GRAPH — STATISTICAL SUMMARY (DONALD TRUMP)
# ============================================================

# Filter only Donald Trump
trump_df = active_dataframe[active_dataframe['person'] == "Donald Trump"]

# Calculate summary statistics
trump_stats = {
    "Mean Votes": trump_df['votes'].mean(),
    "Median Votes": trump_df['votes'].median(),
    "Max Votes": trump_df['votes'].max(),
    "Mean Comments": trump_df['comments'].mean(),
    "Median Comments": trump_df['comments'].median(),
    "Max Comments": trump_df['comments'].max()
}

# Convert to DataFrame for plotting
trump_stats_df = pd.DataFrame(list(trump_stats.items()), columns=['Metric', 'Value'])

plt.figure(figsize=(10,5))
plt.bar(trump_stats_df['Metric'], trump_stats_df['Value'])
plt.title("Statistical Summary — Donald Trump Posts")
plt.xlabel("Metrics")
plt.ylabel("Values")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
