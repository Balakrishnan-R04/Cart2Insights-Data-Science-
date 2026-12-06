from pipeline import load_clean_save, build_order_analysis, create_profile, OUTPUTS
from scipy import stats
import pandas as pd

def run_tests(order_df, item_df):
    results=[]
    # T-test: delivery status vs review score
    groups=[g["review_score"].dropna() for _,g in order_df.groupby("delivery_status") if len(g["review_score"].dropna())>1]
    if len(groups)==2:
        test=stats.ttest_ind(groups[0],groups[1],equal_var=False)
        results.append({"test":"Welch independent t-test","statistic":test.statistic,"p_value":test.pvalue,
                        "interpretation":"Evidence of a difference" if test.pvalue<.05 else "No statistically significant difference"})
    # ANOVA: category vs order value; use item total as category-level spend proxy.
    groups=[g["item_total"].dropna() for _,g in item_df.groupby("category") if len(g["item_total"].dropna())>=2]
    if len(groups)>=2:
        test=stats.f_oneway(*groups)
        results.append({"test":"One-way ANOVA (item value by category)","statistic":test.statistic,"p_value":test.pvalue,
                        "interpretation":"At least one category mean differs" if test.pvalue<.05 else "No statistically significant mean difference"})
    # Chi-square: payment method vs order status
    cross=pd.crosstab(order_df["payment_method"],order_df["order_status"])
    if cross.shape[0]>=2 and cross.shape[1]>=2:
        chi2,p,dof,expected=stats.chi2_contingency(cross)
        results.append({"test":"Chi-square (payment method vs order status)","statistic":chi2,"p_value":p,
                        "interpretation":"Evidence of association" if p<.05 else "No statistically significant association"})
    pd.DataFrame(results).to_csv(OUTPUTS/"statistical_tests.csv",index=False)

def main():
    tables=load_clean_save()
    if not tables:
        print("No files found in data/raw")
        return
    create_profile(tables)
    required={"orders","order_items","payments","reviews","products","customers","sellers"}
    if required.issubset(tables):
        order_df,item_df=build_order_analysis(tables)
        run_tests(order_df,item_df)
        print("Order-level and item-level analysis created.")
    else:
        print("Generic cleaning complete. Add the required related tables for full e-commerce analysis.")
    print("Cleaned data: data/processed | Reports: outputs")
if __name__=="__main__":
    main()
