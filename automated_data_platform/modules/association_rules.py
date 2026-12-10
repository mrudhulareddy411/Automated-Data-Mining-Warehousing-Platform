import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules

def run_apriori_mining(df, transaction_id_col=None, item_col=None, min_support=0.01, min_confidence=0.1, min_lift=1.0):
    """
    Executes Apriori Association Rule Mining:
    - Automatically discovers transaction ID and Item columns if not provided.
    - Transforms dataset into boolean one-hot transaction matrix.
    - Extracts frequent itemsets using Apriori algorithm.
    - Computes association rules with metrics: support, confidence, lift, leverage, conviction.
    - Returns strongest rules sorted by lift & confidence.
    """
    # 1. Identify suitable transaction and item columns if none provided
    col_lower = {c.lower(): c for c in df.columns}
    
    if not transaction_id_col:
        # For retail datasets, group items by Customer_ID or Order_ID
        for cand in ['customer_id', 'order_id', 'transaction_id', 'invoice_no', 'invoiceno', 'bill_id']:
            if cand in col_lower:
                transaction_id_col = col_lower[cand]
                break
                
    if not item_col:
        # Prefer subcategory or category so transactions have high overlap
        for cand in ['subcategory', 'sub_category', 'category', 'product_name', 'item_name', 'description']:
            if cand in col_lower:
                item_col = col_lower[cand]
                break

    if not transaction_id_col or not item_col:
        raise ValueError("Could not find suitable Transaction ID and Item columns. Please specify columns manually.")

    # 2. Build transaction item matrix
    sub_df = df[[transaction_id_col, item_col]].dropna().drop_duplicates()
    
    # Limit to top items if item set is massive
    item_counts = sub_df[item_col].value_counts()
    if len(item_counts) > 60:
        top_items = item_counts.head(50).index
        sub_df = sub_df[sub_df[item_col].isin(top_items)]

    # Crosstab / pivot into boolean transaction matrix
    basket = pd.crosstab(sub_df[transaction_id_col], sub_df[item_col]) > 0

    if basket.empty or basket.shape[0] < 5:
        raise ValueError("Not enough distinct transactions to generate association rules.")

    # 3. Generate frequent itemsets
    min_sup = float(min_support)
    frequent_itemsets = apriori(basket, min_support=min_sup, use_colnames=True)

    if frequent_itemsets.empty:
        # Fallback to lower support if no itemsets found at requested support
        frequent_itemsets = apriori(basket, min_support=max(0.005, min_sup / 2), use_colnames=True)

    if frequent_itemsets.empty:
        return {
            'status': 'NO_RULES',
            'rules': [],
            'frequent_itemsets': [],
            'total_rules': 0,
            'transaction_count': len(basket),
            'item_count': basket.shape[1],
            'transaction_col': transaction_id_col,
            'item_col': item_col,
            'message': 'No frequent itemsets found with given support threshold.'
        }

    frequent_itemsets['length'] = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    
    # 4. Generate association rules
    try:
        rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=float(min_confidence))
    except Exception:
        rules = pd.DataFrame()
    
    if rules.empty:
        return {
            'status': 'NO_RULES',
            'rules': [],
            'frequent_itemsets': frequent_itemsets.head(20).to_dict(orient='records'),
            'total_rules': 0,
            'transaction_count': len(basket),
            'item_count': basket.shape[1],
            'transaction_col': transaction_id_col,
            'item_col': item_col,
            'message': 'Frequent itemsets found, but no rules met the confidence threshold.'
        }

    # Filter by minimum lift
    if min_lift and float(min_lift) > 0:
        rules = rules[rules['lift'] >= float(min_lift)]

    rules = rules.sort_values(by=['lift', 'confidence'], ascending=[False, False])

    # Convert frozensets to readable strings
    rules_list = []
    for _, row in rules.head(50).iterrows():
        antecedents = list(row['antecedents'])
        consequents = list(row['consequents'])
        rules_list.append({
            'antecedents': ", ".join([str(a) for a in antecedents]),
            'consequents': ", ".join([str(c) for c in consequents]),
            'support': round(float(row['support']), 4),
            'confidence': round(float(row['confidence']), 4),
            'lift': round(float(row['lift']), 4)
        })

    itemsets_list = []
    for _, row in frequent_itemsets.sort_values(by='support', ascending=False).head(30).iterrows():
        itemsets_list.append({
            'itemset': ", ".join(list(row['itemsets'])),
            'support': round(float(row['support']), 4),
            'length': int(row['length'])
        })

    return {
        'status': 'SUCCESS',
        'transaction_count': len(basket),
        'item_count': basket.shape[1],
        'total_rules': len(rules_list),
        'rules': rules_list,
        'frequent_itemsets': itemsets_list,
        'transaction_col': transaction_id_col,
        'item_col': item_col
    }
