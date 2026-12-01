"""
====================================================================================================
DỰ ÁN: XÂY DỰNG DATA QUALITY PIPELINE & PHÂN TÍCH KINH DOANH CHUYÊN SÂU - FPT RETAIL (FPT SHOP)
HỌC PHẦN: DA301 - KỸ NĂNG PHÂN TÍCH DỮ LIỆU CÙNG AI AGENT (SESSION 02)
TÁC GIẢ: CHUYÊN VIÊN PHÂN TÍCH DỮ LIỆU (DATA ANALYST) - FPT SHOP
====================================================================================================
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def run_data_pipeline():
    print("=" * 90)
    print("BẮT ĐẦU QUY TRÌNH DATA QUALITY & PREPARATION PIPELINE - FPT RETAIL")
    print("=" * 90)

    # 1. ĐỌC DỮ LIỆU ĐẦU VÀO
    raw_sales_path = 'fpt_shop_raw_sales.csv'
    store_master_path = 'fpt_shop_store_master.csv'

    if not os.path.exists(raw_sales_path) or not os.path.exists(store_master_path):
        raise FileNotFoundError("Không tìm thấy tệp fpt_shop_raw_sales.csv hoặc fpt_shop_store_master.csv!")

    df_raw = pd.read_csv(raw_sales_path)
    df_store = pd.read_csv(store_master_path)

    print(f"[1] Đọc dữ liệu thành công:")
    print(f"    - Raw Sales: {df_raw.shape[0]} dòng, {df_raw.shape[1]} cột")
    print(f"    - Store Master: {df_store.shape[0]} chi nhánh, {df_store.shape[1]} thuộc tính")

    # 2. TIỀN KIỂM TRA & NHẬN DIỆN BẤT THƯỜNG (ANOMALY AUDIT)
    valid_stores = set(df_store['Store_ID'].unique())

    # Quy tắc kiểm tra
    dup_mask = df_raw.duplicated(keep='first')
    cust_null = df_raw['Customer_ID'].isna()
    ws_mask = df_raw['Product_Name'].astype(str) != df_raw['Product_Name'].astype(str).str.strip()
    qty_le_0 = df_raw['Quantity'] <= 0
    store_inv = ~df_raw['Store_ID'].isin(valid_stores)
    disc_gt_50 = df_raw['Discount_Pct'] > 50

    # Gán lý do bất thường phục vụ Data Governance
    reasons = pd.Series(index=df_raw.index, dtype='str')
    reasons[dup_mask] = 'Duplicate row (Trùng lặp hoàn toàn)'
    reasons[cust_null] = 'Missing Customer_ID (Khuyết thiếu Customer_ID)'
    reasons[ws_mask] = 'Whitespace in Product_Name (Khoảng trắng thừa Product_Name)'
    reasons[qty_le_0] = 'Negative/Zero Quantity (Số lượng <= 0)'
    reasons[store_inv] = 'Invalid Store_ID (Store_ID không tồn tại trong store_master)'
    reasons[disc_gt_50] = 'Outlier Discount (Discount_Pct > 50%)'

    quarantine_mask = dup_mask | cust_null | ws_mask | qty_le_0 | store_inv | disc_gt_50

    # 3. PHÂN TÁCH VÙNG CÁCH LY (QUARANTINE) VÀ TẬP DỮ LIỆU SẠCH (CLEAN)
    df_quarantine = df_raw[quarantine_mask].copy()
    df_quarantine['Anomaly_Reason'] = reasons[quarantine_mask]

    df_clean = df_raw[~quarantine_mask].copy()

    # Kiểm tra Control Totals
    total_raw = len(df_raw)
    total_clean = len(df_clean)
    total_quarantine = len(df_quarantine)

    print(f"\n[2] Đối soát Control Totals:")
    print(f"    - Tổng bản ghi đầu vào: {total_raw} dòng")
    print(f"    - Bản ghi cách ly (Quarantine): {total_quarantine} dòng (Kỳ vọng: 25)")
    print(f"    - Bản ghi chuẩn hóa sạch (Clean): {total_clean} dòng (Kỳ vọng: 340)")
    assert total_quarantine == 25, f"Lỗi: Số dòng cách ly {total_quarantine} != 25"
    assert total_clean == 340, f"Lỗi: Số dòng sạch {total_clean} != 340"
    assert total_clean + total_quarantine == total_raw, "Lỗi: Tổng không khớp!"
    print("    -> ĐỐI SOÁT KHỚP 100% CONTROL TOTALS!")

    # 4. CHUẨN HÓA DỮ LIỆU TRÊN TẬP SẠCH (CLEAN SALES)
    # A. Chuẩn hóa Order_Date về chuẩn ISO 8601 (YYYY-MM-DD)
    def parse_iso_date(d_str):
        d_str = str(d_str).strip()
        if '/' in d_str:
            return pd.to_datetime(d_str, format='%d/%m/%Y').strftime('%Y-%m-%d')
        elif '-' in d_str:
            parts = d_str.split('-')
            if len(parts[0]) == 4:
                return d_str
            else:
                return pd.to_datetime(d_str, format='%m-%d-%Y').strftime('%Y-%m-%d')
        return pd.to_datetime(d_str).strftime('%Y-%m-%d')

    df_clean['Order_Date'] = df_clean['Order_Date'].apply(parse_iso_date)

    # B. Ánh xạ Product_Category về đúng 4 nhóm chuẩn
    category_mapping = {
        'Dien thoai': 'Smartphone',
        'Laptop': 'Laptop',
        'Tablet': 'Tablet',
        'Phu kien': 'Phụ kiện',
        'Gia dung thong minh': 'Phụ kiện'
    }
    df_clean['Product_Category'] = df_clean['Product_Category'].map(category_mapping)

    # C. Làm sạch khoảng trắng tên sản phẩm
    df_clean['Product_Name'] = df_clean['Product_Name'].str.strip()

    # 5. XUẤT CÁC TỆP DỮ LIỆU SẠCH VÀ CÁCH LY
    clean_output_path = 'clean_sales.csv'
    quarantine_output_path = 'quarantine_sales.csv'
    df_clean.to_csv(clean_output_path, index=False, encoding='utf-8-sig')
    df_quarantine.to_csv(quarantine_output_path, index=False, encoding='utf-8-sig')
    print(f"\n[3] Xuất file thành công:")
    print(f"    - Đã lưu {clean_output_path} ({len(df_clean)} dòng)")
    print(f"    - Đã lưu {quarantine_output_path} ({len(df_quarantine)} dòng)")

    # 6. TÍNH TOÁN CÁC CHỈ SỐ KINH DOANH VÀ KẾT NỐI STORE MASTER
    df_clean['Gross_Amount_VND'] = df_clean['Quantity'] * df_clean['Unit_Price_VND']
    df_merged = df_clean.merge(df_store, on='Store_ID', how='left')

    print("\n" + "=" * 90)
    print("BÁO CÁO KẾT QUẢ THỐNG KÊ KINH DOANH - TẬP DỮ LIỆU SẠCH (340 ĐƠN)")
    print("=" * 90)

    # Bảng 1: Kênh bán hàng
    ch_agg = df_merged.groupby('Sales_Channel').agg(
        Don_Hang=('Order_ID', 'count'),
        San_Luong=('Quantity', 'sum'),
        DT_Gop_VND=('Gross_Amount_VND', 'sum'),
        DT_Thuan_VND=('Net_Amount_VND', 'sum'),
        Chiet_Khau_TB_Pct=('Discount_Pct', 'mean')
    ).reset_index()
    ch_agg['Ty_Trong_DT_Pct'] = (ch_agg['DT_Thuan_VND'] / df_merged['Net_Amount_VND'].sum()) * 100
    print("\n--- 1. HIỆU SUẤT THEO KÊNH BÁN HÀNG ---")
    print(ch_agg.to_string(index=False))

    # Bảng 2: Nhóm sản phẩm
    cat_agg = df_merged.groupby('Product_Category').agg(
        Don_Hang=('Order_ID', 'count'),
        San_Luong=('Quantity', 'sum'),
        DT_Gop_VND=('Gross_Amount_VND', 'sum'),
        DT_Thuan_VND=('Net_Amount_VND', 'sum'),
        Chiet_Khau_TB_Pct=('Discount_Pct', 'mean')
    ).reset_index()
    cat_agg['Ty_Trong_DT_Pct'] = (cat_agg['DT_Thuan_VND'] / df_merged['Net_Amount_VND'].sum()) * 100
    print("\n--- 2. HIỆU SUẤT THEO 4 NHÓM SẢN PHẨM CHUẨN ---")
    print(cat_agg.to_string(index=False))

    # Bảng 3: Vùng miền
    reg_agg = df_merged.groupby('Region').agg(
        Don_Hang=('Order_ID', 'count'),
        San_Luong=('Quantity', 'sum'),
        DT_Gop_VND=('Gross_Amount_VND', 'sum'),
        DT_Thuan_VND=('Net_Amount_VND', 'sum'),
        Chiet_Khau_TB_Pct=('Discount_Pct', 'mean')
    ).reset_index()
    reg_agg['Ty_Trong_DT_Pct'] = (reg_agg['DT_Thuan_VND'] / df_merged['Net_Amount_VND'].sum()) * 100
    print("\n--- 3. HIỆU SUẤT THEO VÙNG MIỀN ---")
    print(reg_agg.to_string(index=False))

    # Bảng 4: Hạng cửa hàng
    tier_agg = df_merged.groupby('Store_Tier').agg(
        Don_Hang=('Order_ID', 'count'),
        San_Luong=('Quantity', 'sum'),
        DT_Gop_VND=('Gross_Amount_VND', 'sum'),
        DT_Thuan_VND=('Net_Amount_VND', 'sum'),
        Chiet_Khau_TB_Pct=('Discount_Pct', 'mean')
    ).reset_index()
    tier_agg['Ty_Trong_DT_Pct'] = (tier_agg['DT_Thuan_VND'] / df_merged['Net_Amount_VND'].sum()) * 100
    print("\n--- 4. HIỆU SUẤT THEO HẠNG CỬA HÀNG ---")
    print(tier_agg.to_string(index=False))

    # Bảng chéo: Doanh thu thuần
    print("\n--- 5. BẢNG CHÉO: DOANH THU THUẦN (VND) (KÊNH BÁN X NGÀNH HÀNG) ---")
    crosstab_rev = pd.crosstab(df_merged['Sales_Channel'], df_merged['Product_Category'],
                               values=df_merged['Net_Amount_VND'], aggfunc='sum', margins=True, margins_name='Tổng cộng')
    print(crosstab_rev.map(lambda x: f"{x:,.0f} đ"))

    # Bảng chéo: Chiết khấu trung bình
    print("\n--- 6. BẢNG CHÉO: TỶ LỆ CHIẾT KHẤU TB (%) (KÊNH BÁN X NGÀNH HÀNG) ---")
    crosstab_disc = pd.crosstab(df_merged['Sales_Channel'], df_merged['Product_Category'],
                                values=df_merged['Discount_Pct'], aggfunc='mean', margins=True, margins_name='TB Chung')
    print(crosstab_disc.map(lambda x: f"{x:.2f}%"))

    # 7. VẼ VÀ XUẤT 3 BIỂU ĐỒ BÁO CÁO (CHARTS)
    print("\n" + "=" * 90)
    print("VẼ VÀ LƯU 3 BIỂU ĐỒ TRỰC QUAN HÓA (300 DPI PNG)")
    print("=" * 90)
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    plt.rcParams['font.family'] = 'DejaVu Sans'
    plt.rcParams['axes.unicode_minus'] = False

    # Chart 1: Channel Performance
    fig, ax1 = plt.subplots(figsize=(10, 6), dpi=300)
    channels = ['POS_Store', 'Telesales', 'Online_Web', 'Shopee_Mall']
    ch_p = df_merged.groupby('Sales_Channel').agg(
        Net_Rev=('Net_Amount_VND', 'sum'),
        Qty=('Quantity', 'sum'),
        Avg_Disc=('Discount_Pct', 'mean')
    ).reindex(channels)
    ch_p['Net_Rev_B'] = ch_p['Net_Rev'] / 1e9

    x = np.arange(len(channels))
    width = 0.35
    c1, c2 = '#005baa', '#f26f21'

    r1 = ax1.bar(x - width/2, ch_p['Net_Rev_B'], width, label='Doanh thu thuần (Tỷ VNĐ)', color=c1, alpha=0.9)
    ax1.set_ylabel('Doanh thu thuần (Tỷ VNĐ)', color=c1, fontsize=12, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=c1)
    ax1.set_ylim(0, 2.2)

    ax2 = ax1.twinx()
    r2 = ax2.bar(x + width/2, ch_p['Avg_Disc'], width, label='Chiết khấu TB (%)', color=c2, alpha=0.9)
    ax2.set_ylabel('Chiết khấu TB (%)', color=c2, fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor=c2)
    ax2.set_ylim(0, 8.0)

    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{c}\n({ch_p.loc[c, 'Qty']} sp)" for c in channels], fontsize=11, fontweight='bold')
    plt.title('FPT SHOP - SO SÁNH HIỆU SUẤT KÊNH BÁN HÀNG\nDoanh thu, Sản lượng và Tỷ lệ chiết khấu', fontsize=14, fontweight='bold', pad=15)

    for r in r1:
        h = r.get_height()
        ax1.annotate(f'{h:.2f}B', xy=(r.get_x() + r.get_width()/2, h), xytext=(0, 4),
                     textcoords="offset points", ha='center', va='bottom', fontsize=10, fontweight='bold', color=c1)
    for r in r2:
        h = r.get_height()
        ax2.annotate(f'{h:.2f}%', xy=(r.get_x() + r.get_width()/2, h), xytext=(0, 4),
                     textcoords="offset points", ha='center', va='bottom', fontsize=10, fontweight='bold', color=c2)

    l1, lab1 = ax1.get_legend_handles_labels()
    l2, lab2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lab1 + lab2, loc='upper right', frameon=True)
    plt.tight_layout()
    chart1_file = 'chart_1_channel_performance.png'
    plt.savefig(chart1_file)
    plt.close()
    print(f"    - Đã lưu {chart1_file}")

    # Chart 2: Category & Region Structure
    fig, (ax_cat, ax_reg) = plt.subplots(1, 2, figsize=(15, 6), dpi=300)
    cat_d = df_merged.groupby('Product_Category')['Net_Amount_VND'].sum() / 1e9
    cat_colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    ax_cat.pie(cat_d, labels=cat_d.index, autopct='%1.1f%%', startangle=140,
               colors=cat_colors, explode=(0.04, 0.04, 0.04, 0.04),
               textprops={'fontsize': 11, 'fontweight': 'bold'})
    ax_cat.set_title('Cơ cấu Doanh thu theo 4 Ngành hàng\nTổng: 5.50 Tỷ VNĐ', fontsize=13, fontweight='bold')

    reg_c = df_merged.pivot_table(index='Region', columns='Product_Category', values='Net_Amount_VND', aggfunc='sum') / 1e6
    reg_order = ['Mien Nam', 'Mien Trung', 'Mien Tay', 'Tay Nguyen', 'Mien Bac']
    reg_c = reg_c.reindex(reg_order)
    reg_c.plot(kind='bar', stacked=True, ax=ax_reg, color=cat_colors, alpha=0.9, edgecolor='white')
    ax_reg.set_title('Cơ cấu Doanh thu Vùng miền theo Ngành hàng (Triệu VNĐ)', fontsize=13, fontweight='bold')
    ax_reg.set_xlabel('Vùng miền', fontsize=11, fontweight='bold')
    ax_reg.set_ylabel('Doanh thu thuần (Triệu VNĐ)', fontsize=11, fontweight='bold')
    ax_reg.set_xticklabels(reg_order, rotation=0, fontsize=10, fontweight='bold')
    ax_reg.legend(title='Ngành hàng', loc='upper right', frameon=True)
    plt.suptitle('FPT SHOP - CƠ CẤU DOANH THU THEO NGÀNH HÀNG VÀ VÙNG MIỀN', fontsize=15, fontweight='bold', y=1.02)
    plt.tight_layout()
    chart2_file = 'chart_2_category_region.png'
    plt.savefig(chart2_file)
    plt.close()
    print(f"    - Đã lưu {chart2_file}")

    # Chart 3: Data Governance Audit
    fig, (ax_e1, ax_e2) = plt.subplots(1, 2, figsize=(14, 6), dpi=300)
    err_s = df_quarantine.groupby('Anomaly_Reason').agg(
        So_Don=('Order_ID', 'count'),
        Gia_Tri_Net=('Net_Amount_VND', lambda x: x.abs().sum())
    ).reset_index()

    labels_map = {
        'Missing Customer_ID (Khuyết thiếu Customer_ID)': 'Khuyết Customer_ID\n(Mất dấu CRM 360)',
        'Whitespace in Product_Name (Khoảng trắng thừa Product_Name)': 'Khoảng trắng SKU\n(Lỗi chuỗi ETL)',
        'Duplicate row (Trùng lặp hoàn toàn)': 'Đơn trùng lặp\n(Đội doanh thu ảo)',
        'Negative/Zero Quantity (Số lượng <= 0)': 'Số lượng âm\n(Lỗi hàng trả kho)',
        'Invalid Store_ID (Store_ID không tồn tại trong store_master)': 'Sai khóa ngoại Store\n(Treo hạch toán)',
        'Outlier Discount (Discount_Pct > 50%)': 'Chiết khấu > 50%\n(Xói mòn lợi nhuận)'
    }
    err_s['Nhan_Loi'] = err_s['Anomaly_Reason'].map(labels_map)
    err_s = err_s.sort_values(by='So_Don', ascending=True)

    c_audit = sns.color_palette("mako", len(err_s))
    b1 = ax_e1.barh(err_s['Nhan_Loi'], err_s['So_Don'], color=c_audit, edgecolor='black', alpha=0.85)
    ax_e1.set_title('Số bản ghi cách ly theo loại lỗi (Tổng: 25)', fontsize=12, fontweight='bold')
    ax_e1.set_xlabel('Số đơn vi phạm', fontsize=11, fontweight='bold')
    for b in b1:
        w = b.get_width()
        ax_e1.annotate(f'{int(w)} đơn ({w/25*100:.1f}%)', xy=(w, b.get_y() + b.get_height()/2),
                       xytext=(5, 0), textcoords='offset points', ha='left', va='center', fontsize=9, fontweight='bold')
    ax_e1.set_xlim(0, 9)

    err_s['Trieu_VND'] = err_s['Gia_Tri_Net'] / 1e6
    b2 = ax_e2.barh(err_s['Nhan_Loi'], err_s['Trieu_VND'], color='#d9534f', edgecolor='black', alpha=0.85)
    ax_e2.set_title('Giá trị tài chính bị ảnh hưởng (Triệu VNĐ)', fontsize=12, fontweight='bold')
    ax_e2.set_xlabel('Giá trị chịu rủi ro (Triệu VNĐ)', fontsize=11, fontweight='bold')
    for b in b2:
        w = b.get_width()
        ax_e2.annotate(f'{w:.1f}M', xy=(w, b.get_y() + b.get_height()/2),
                       xytext=(5, 0), textcoords='offset points', ha='left', va='center', fontsize=9, fontweight='bold')
    ax_e2.set_xlim(0, 210)

    plt.suptitle('FPT SHOP - KIỂM TOÁN QUẢN TRỊ DỮ LIỆU SỐ (25 BẢN GHI CÁCH LY)', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    chart3_file = 'chart_3_data_governance_audit.png'
    plt.savefig(chart3_file)
    plt.close()
    print(f"    - Đã lưu {chart3_file}")

    print("\n" + "=" * 90)
    print("HOÀN THÀNH TOÀN DIỆN PIPELINE!")
    print("=" * 90)

if __name__ == '__main__':
    run_data_pipeline()
