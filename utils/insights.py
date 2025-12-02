import pandas as pd

def generate_insight(df_region: pd.DataFrame) -> str:
    if df_region is None or df_region.empty:
        return "No data available for this selection."

    cols = df_region.columns
    has_rev = "Revenue" in cols
    has_qty = "Quantity" in cols
    has_prod = "Product" in cols

    lines = []

    if has_rev:
        total_rev = df_region["Revenue"].sum()
        avg_rev = df_region["Revenue"].mean()
        lines.append(f"• Total revenue for this selection is **₹{total_rev:,.0f}**.")
        lines.append(f"• Average revenue per order is around **₹{avg_rev:,.0f}**.")

    if has_qty:
        total_qty = df_region["Quantity"].sum()
        lines.append(f"• Total quantity sold is **{total_qty} units**.")

    if has_prod and (has_rev or has_qty):
        metric_col = "Revenue" if has_rev else "Quantity"
        prod_group = (
            df_region.groupby("Product")[metric_col]
            .sum()
            .sort_values(ascending=False)
        )
        top_prod = prod_group.index[0]
        top_val = prod_group.iloc[0]
        lines.append(
            f"• Best-performing product by {metric_col.lower()} is "
            f"**{top_prod}** with **{top_val:,.0f}** total."
        )
        if len(prod_group) > 1:
            second = prod_group.iloc[1]
            diff = top_val - second
            lines.append(
                f"• It beats the next product by about **{diff:,.0f}** "
                f"{metric_col.lower()}."
            )

    if "Date" in cols and has_rev:
        df_day = (
            df_region.groupby("Date")["Revenue"]
            .sum()
            .reset_index()
            .sort_values("Date")
        )
        if len(df_day) >= 2:
            first = df_day["Revenue"].iloc[0]
            last = df_day["Revenue"].iloc[-1]
            change = last - first
            direction = "increase" if change > 0 else "decrease"
            lines.append(
                f"• From first to last day in the range, "
                f"revenue shows a **{direction} of {change:,.0f}**."
            )

    if not lines:
        return "Data loaded, but not enough numeric columns for insights."
    return "\n".join(lines)
