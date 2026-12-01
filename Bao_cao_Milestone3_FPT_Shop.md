# BÁO CÁO PHÂN TÍCH QUẢN TRỊ KINH DOANH SỐ & CHẤT LƯỢNG DỮ LIỆU ĐA KÊNH
## HỆ THỐNG BÁN LẺ CÔNG NGHỆ FPT SHOP (FPT RETAIL)

**Kính gửi:** Ban Điều hành Khối Bán lẻ & Ban Chuyển đổi số (FPT Retail / FPT Shop)  
**Đơn vị thực hiện:** Nhóm Phân tích Dữ liệu Kinh doanh (Business Intelligence & Data Analytics)  
**Thời gian lập báo cáo:** Tháng 10/2024 (Dữ liệu giao dịch tháng 10/2024)  
**Học phần nghiên cứu:** DA301 - Data Quality & Preparation Agent (Milestone 3)  
**Bộ dữ liệu thẩm định:** `fpt_shop_raw_sales.csv` (365 dòng), `fpt_shop_store_master.csv` (30 dòng), `DATA_DICTIONARY.md`

---

## PHẦN 1: TÓM TẮT PHƯƠNG PHÁP & KẾT QUẢ TÍNH TOÁN

### 1.1. Kiến trúc Data Quality Pipeline tự động hóa cùng AI Agent
Trong môi trường bán lẻ đa kênh (Omnichannel) quy mô hàng trăm điểm bán và hàng chục nghìn lượt giao dịch mỗi ngày, chất lượng dữ liệu đầu vào là điều kiện tiên quyết quyết định độ chính xác của báo cáo tài chính, hiệu quả chiến dịch marketing và sự hài lòng của khách hàng. 

Đường ống làm sạch dữ liệu tự động **(Data Quality & Quarantine Pipeline)** được thiết kế dựa trên tiêu chuẩn quốc tế DAMA-DMBOK, tích hợp cơ chế thẩm định đa tầng:

```
[ Giao dịch thô đa kênh: POS, Web, Telesales, Shopee ] (365 bản ghi)
                               │
                               ▼
        [ BỘ TIỀN KIỂM SOÁT & QUÉT NGOẠI LAI (QUARANTINE FILTER) ]
   ┌───────────────────────────────────────────────────────────────┐
   │ 1. Uniqueness Gate: Quét bản ghi trùng lặp hoàn toàn         │
   │ 2. Completeness Gate: Bắt buộc định danh Customer_ID          │
   │ 3. Conformity Gate: Chuẩn hóa ngày (ISO-8601) & Trim khoảng trắng│
   │ 4. Business Rule Gate: Chặn Quantity <= 0 & Chiết khấu > 50% │
   │ 5. Referential Integrity Gate: Đối chiếu khóa ngoại Store_ID  │
   └───────────────────────────────┬───────────────────────────────┘
                  │                │
       [Dữ liệu vi phạm]           │ [Dữ liệu đạt chuẩn sau chuẩn hóa]
                  ▼                ▼
     [quarantine_records.csv]     [clean_sales.csv]
          (25 bản ghi)               (340 bản ghi)
                  │                        │
                  ▼                        ▼
       [Báo cáo Rủi ro vận hành]     [Phân tích Quản trị Kinh doanh số]
       (ERR_01 đến ERR_05)           (Kênh, Nhóm hàng, Vùng miền, AOV)
```

1. **Tự động chuẩn hóa (*In-place Standardization*):** Các bản ghi có lỗi định dạng có thể phục hồi (6 bản ghi sai định dạng ngày `DD/MM/YYYY` hoặc `MM-DD-YYYY`) được bộ chuẩn hóa đưa về chuẩn `YYYY-MM-DD`. Danh mục sản phẩm được chuẩn hóa tiếng Việt có dấu.
2. **Cơ chế cách ly an toàn (*Quarantine Isolation*):** Toàn bộ các bản ghi vi phạm tính toàn vẹn tham chiếu, thiếu khóa định danh, trùng lặp hoặc vi phạm logic kinh doanh được chuyển sang vùng cách ly `quarantine_records.csv`, gắn nhãn mã lỗi tiêu chuẩn từ `ERR_01` đến `ERR_05` để kiểm toán nghiệp vụ mà không làm gián đoạn luồng phân tích kinh doanh.

---

### 1.2. Bảng kiểm chứng cân bằng (Control Totals)

Bảng đối soát đảm bảo tính toàn vẹn 100%, không xảy ra hiện tượng thất thoát hay nhân đôi số liệu trong quá trình tiền kiểm định:

$$\text{Tổng đầu vào (365 dòng)} = \text{Đạt chuẩn Clean (340 dòng)} + \text{Cách ly Quarantine (25 dòng)}$$

| Phân vùng dữ liệu | Số bản ghi | Tỷ lệ (%) | Doanh thu gộp (Gross VND) | Doanh thu thuần (Net VND) | Trạng thái kỹ thuật |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **1. Dữ liệu thô ban đầu (Raw Sales)** | **365** | **100.00%** | **6,236,130,000** | **5,892,995,500** | Tập dữ liệu thô bao gồm 360 dòng gốc + 5 dòng nhân bản |
| **2. Dữ liệu sạch đạt chuẩn (Clean Dataset)** | **340** | **93.15%** | **5,779,210,000** | **5,496,893,500** | Đã chuẩn hóa Order_Date và Product_Category |
| **3. Dữ liệu lỗi cách ly (Quarantine Filter)** | **25** | **6.85%** | **456,920,000** | **396,102,000** | Cách ly theo 5 mã lỗi chất lượng dữ liệu |
| **KIỂM CHỨNG CÂN BẰNG (BALANCE CHECK)** | **340 + 25 = 365** | **100.00%** | **6,236,130,000** | **5,892,995,500** | **KHỚP CHÍNH XÁC TUYỆT ĐỐI 100%** |

---

### 1.3. Bảng đối chiếu 7 nhóm bất thường & Ánh xạ bộ mã lỗi chuẩn (ERR_01 đến ERR_05)

| STT | Nhóm bất thường thực tế | Mã lỗi | Chiều dữ liệu (DAMA) | Số lượng | Doanh thu thuần Net (VNĐ) | Hành động trong Pipeline |
| :---: | :--- | :---: | :--- | :---: | :---: | :--- |
| **1** | **Trùng lặp hoàn toàn** | **`ERR_01`** | Tính duy nhất (*Uniqueness*) | 5 | 141,407,500 | Cách ly vào `quarantine_records.csv` |
| **2** | **Customer_ID bị null** | **`ERR_02`** | Tính đầy đủ (*Completeness*) | 7 | 173,781,500 | Cách ly vào `quarantine_records.csv` |
| **3** | **Sai định dạng ngày Order_Date** | **`ERR_03`** | Tính chuẩn hóa (*Conformity*) | 6 | 80,672,500 | Chuẩn hóa về `YYYY-MM-DD` vào `clean_sales.csv` |
| **4** | **Product_Name thừa khoảng trắng** | **`ERR_03`** | Tính chuẩn hóa (*Conformity*) | 5 | 80,495,000 | Cách ly vào `quarantine_records.csv` chờ trim catalog |
| **5** | **Quantity $\le$ 0 (Hàng hoàn trả)** | **`ERR_04`** | Quy tắc nghiệp vụ (*Business Rule*) | 3 | -33,220,500 | Cách ly vào `quarantine_records.csv` |
| **6** | **Discount_Pct > 50% (Ngoại lai 85%)** | **`ERR_04`** | Miền giá trị (*Domain Range*) | 2 | 3,252,000 | Cách ly vào `quarantine_records.csv` |
| **7** | **Store_ID vi phạm khóa ngoại** | **`ERR_05`** | Toàn vẹn tham chiếu (*Integrity*) | 3 | 30,386,500 | Cách ly vào `quarantine_records.csv` |

#### Phân bổ 25 bản ghi cách ly theo 5 nhóm mã lỗi chính thức:
| Mã lỗi | Mô tả phân loại rủi ro | Số bản ghi | Tỷ lệ (%) | Gross rủi ro (VNĐ) | Net rủi ro (VNĐ) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **`ERR_01`** | Trùng lặp dữ liệu đơn hàng (*Duplicate rows*) | 5 | 20.0% | 142,830,000 | 141,407,500 |
| **`ERR_02`** | Khuyết thiếu định danh khách hàng (*Customer_ID is null*) | 7 | 28.0% | 181,240,000 | 173,781,500 |
| **`ERR_03`** | Tên sản phẩm thừa khoảng trắng (*Product_Name whitespace*) | 5 | 20.0% | 88,940,000 | 80,495,000 |
| **`ERR_04`** | Vi phạm logic kinh doanh (*Quantity $\le$ 0* & *Discount > 50%*) | 5 | 20.0% | 56,150,000 | 36,472,500 |
| **`ERR_05`** | Chi nhánh không tồn tại trong Master (*Orphan Store_ID*) | 3 | 12.0% | 33,380,000 | 30,386,500 |
| **TỔNG** | **Toàn bộ bản ghi trong quarantine_records.csv** | **25** | **100.0%** | **502,540,000** | **462,542,500** |

*(Ghi chú: Giá trị rủi ro của ERR_04 được tính theo tổng độ lệch giá trị tuyệt đối giao dịch)*

---

### 1.4. Bảng tổng hợp chỉ số kinh doanh số (Trên 340 bản ghi sạch)

#### A. Hiệu suất theo Kênh bán hàng (Omnichannel):
| Kênh bán hàng | Số đơn hàng | Sản lượng bán | Doanh thu gộp (VNĐ) | Doanh thu thuần (VNĐ) | Tỷ trọng DT | AOV (VNĐ/đơn) | Chiết khấu TB (%) | Chiết khấu trọng số (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **POS_Store** | **87** | **139** | **1,711,730,000** | **1,628,881,000** | **29.63%** | **18,722,770** | **5.52%** | **4.84%** |
| **Telesales** | **92** | **132** | **1,501,780,000** | **1,425,980,000** | **25.94%** | **15,499,783** | **4.84%** | **5.05%** |
| **Online_Web** | **77** | **112** | **1,336,620,000** | **1,276,963,000** | **23.23%** | **16,583,935** | **4.87%** | **4.46%** |
| **Shopee_Mall** | **84** | **118** | **1,229,080,000** | **1,165,069,500** | **21.20%** | **13,869,875** | **5.42%** | **5.21%** |
| **TỔNG CỘNG** | **340** | **501** | **5,779,210,000** | **5,496,893,500** | **100.00%** | **16,167,334** | **5.17%** | **4.89%** |

#### B. Cơ cấu theo Nhóm ngành hàng (Product Category):
| Nhóm ngành hàng | Số đơn hàng | Sản lượng bán | Doanh thu thuần (VNĐ) | Tỷ trọng Doanh thu (%) | AOV (VNĐ/đơn) | Chiết khấu TB (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Laptop** | 75 | 112 | 1,941,812,500 | **35.33%** | 25,890,833 | 5.40% |
| **Điện thoại** | 58 | 83 | 1,936,504,000 | **35.23%** | 33,388,000 | 4.05% |
| **Tablet** | 65 | 95 | 1,018,159,500 | **18.52%** | 15,663,992 | 6.00% |
| **Gia dụng** | 65 | 83 | 341,471,500 | **6.21%** | 5,253,408 | 4.23% |
| **Phụ kiện** | 77 | 128 | 258,946,000 | **4.71%** | 3,362,935 | 5.84% |
| **TỔNG CỘNG** | **340** | **501** | **5,496,893,500** | **100.00%** | **16,167,334** | **5.17%** |

#### C. Cơ cấu theo Vùng miền (Region) & Hạng cửa hàng (Store Tier):
| Phân loại | Nhóm / Phân khúc | Số đơn | Sản lượng | Doanh thu thuần (VNĐ) | Tỷ trọng Doanh thu (%) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Vùng miền** | **Miền Nam** | 78 | 111 | 1,284,233,000 | **23.36%** |
| | **Miền Trung** | 72 | 111 | 1,231,625,000 | **22.41%** |
| | **Miền Tây** | 69 | 92 | 1,023,131,500 | **18.61%** |
| | **Tây Nguyên** | 60 | 87 | 981,807,500 | **17.86%** |
| | **Miền Bắc** | 61 | 100 | 976,096,500 | **17.76%** |
| **Hạng cửa hàng** | **Flagship** | 147 | 214 | 2,557,685,500 | **46.53%** |
| | **Mini** | 101 | 145 | 1,479,177,000 | **26.91%** |
| | **Standard** | 92 | 142 | 1,460,031,000 | **26.56%** |

---

## PHẦN 2: NHẬN ĐỊNH CHUYÊN SÂU KÈM MINH CHỨNG SỐ LIỆU

### Nhận định 1: Quản trị bán lẻ đa kênh (Omnichannel) – Sự đánh đổi giữa quy mô giao dịch và chất lượng biên lợi nhuận

![Biểu đồ hiệu suất đa kênh](chart_2_omnichannel_performance.png)

Từ dữ liệu phân tích tại Bảng 4 và Biểu đồ 2, bức tranh kinh doanh đa kênh của FPT Shop thể hiện rõ sự phân hóa chiến lược giữa 3 kênh chủ lực:

1. **POS_Store giữ vai trò "mỏ neo" giá trị đơn hàng (AOV cao nhất):**
   - Kênh cửa hàng vật lý đóng góp doanh thu lớn nhất chuỗi: **1,628,881,000 VNĐ** (chiếm 29.63% toàn hệ thống).
   - Đáng chú ý, POS_Store đạt giá trị đơn hàng trung bình (AOV) cao nhất vượt trội: **18,722,770 VNĐ/đơn**, cao hơn Telesales **+20.8%** và cao hơn Shopee_Mall **+35.0%**. Điều này phản ánh rõ nét tâm lý tiêu dùng công nghệ: với các thiết bị giá trị cao (iPhone, MacBook, Laptop Gaming trên 20-30 triệu), khách hàng vẫn ưu tiên trải nghiệm trực tiếp tại cửa hàng để được nhân viên tư vấn, mở hộp kiểm tra máy và kích hoạt bảo hành.
2. **Telesales – Cỗ máy chốt đơn hiệu quả với chiết khấu kỷ luật nhất:**
   - Kênh Telesales dẫn đầu hệ thống về số lượng đơn hàng chốt thành công (**92 đơn**), mang lại **1,425,980,000 VNĐ** doanh thu thuần.
   - Telesales duy trì tỷ lệ chiết khấu trung bình thấp nhất hệ thống (**4.84%**), chứng minh năng lực tư vấn giải pháp và thuyết phục khách hàng của đội ngũ điện thoại viên dựa trên giá trị sản phẩm chứ không phụ thuộc vào giảm giá sốc để câu khách.
3. **Shopee_Mall – Áp lực "bẫy chiết khấu" và AOV phân khúc thấp:**
   - Mặc dù đạt 84 đơn hàng, Shopee_Mall ghi nhận doanh thu thuần thấp nhất trong 3 kênh: **1,165,069,500 VNĐ** (chiếm 21.20%).
   - Kênh sàn TMĐT có AOV thấp nhất chuỗi (**13,869,875 VNĐ/đơn**) nhưng lại có tỷ lệ chiết khấu trọng số thực tế cao nhất (**5.21%**). Nguyên nhân do đặc thù hành vi người mua trên sàn thường săn đón deal flash sale, voucher của shop và xu hướng mua các dòng máy tầm trung, phụ kiện giá rẻ. Nếu không kiểm soát chặt cơ cấu hoa hồng sàn và ngân sách voucher, Shopee_Mall có nguy cơ bào mòn biên lợi nhuận gộp toàn chuỗi.

---

### Nhận định 2: Quản trị dữ liệu số (Data Governance) – Lỗ hổng vận hành và nguy cơ thất thoát tài chính từ 25 bản ghi cách ly

![Biểu đồ rủi ro cách ly dữ liệu](chart_1_quarantine_errors.png)

Phân tích chuyên sâu 25 bản ghi bị cách ly tại Bảng 3 và Biểu đồ 1 đã làm rõ 3 điểm nghẽn nghiêm trọng trong hệ thống quản trị dữ liệu giao dịch:

1. **Lỗ hổng khóa ngoại `ERR_05` làm tê liệt hạch toán 30.39 triệu VNĐ:**
   - Có 3 giao dịch (`ORD_10077`, `ORD_10185`, `ORD_10315`) ghi nhận các mã cửa hàng ngoại lai `FPT_990` và `FPT_992` – hoàn toàn không tồn tại trong danh mục 30 cửa hàng Master.
   - Tổng giá trị doanh thu thuần bị treo hạch toán lên tới **30,386,500 VNĐ** (Gross: 33,380,000 VNĐ). 
   - *Hệ quả vận hành:* Toàn bộ số tiền này không thể ghi nhận doanh thu vào bất kỳ P&L chi nhánh nào, gây sai lệch báo cáo KPI của Giám đốc vùng, không thể quyết toán hoa hồng cho nhân viên bán hàng và làm lệch sổ cái kế toán đối soát giữa POS/OMS và ERP.
2. **Khuyết thiếu Customer_ID `ERR_02` gây "mù dữ liệu" 173.78 triệu VNĐ:**
   - 7 giao dịch bị bỏ trống trường `Customer_ID` (chiếm **1.92%** tổng đơn hàng).
   - Tổng giá trị giao dịch của nhóm khách hàng "vô danh" này lên tới **173,781,500 VNĐ** (chiếm tới **2.95%** tổng doanh thu thô của chuỗi). Đặc biệt có đơn hàng lớn `ORD_10142` trị giá **74.95 triệu VNĐ** (mua 5 máy iPad Air 5) nhưng không gắn với bất kỳ mã khách hàng nào.
   - *Hệ quả vận hành:* Doanh nghiệp hoàn toàn mất dấu vết chân dung khách hàng 360 độ (Customer 360). Khách hàng không được tích điểm FPT Loyalty, không thể tra cứu lịch sử để phục vụ bảo hành điện tử chính hãng, và bộ phận Marketing không thể đưa khách hàng này vào phễu Remarketing/Cross-selling các gói bảo hành mở rộng hay phụ kiện.
3. **Thất thoát biên lợi nhuận nghiêm trọng từ chiết khấu bất thường `ERR_04` (> 50%):**
   - 2 giao dịch (`ORD_10105` - Laptop Dell Inspiron và `ORD_10240` - Tai nghe AirPods Pro 2) được áp dụng mức giảm giá dị biệt lên tới **85%**.
   - Doanh thu niêm yết (Gross) là **21,680,000 VNĐ**, nhưng số tiền thực thu về chỉ vỏn vẹn **3,252,000 VNĐ** (tổng giảm giá lên tới 18,428,000 VNĐ).
   - So với trần chiết khấu tối đa theo thẩm quyền cho phép của FPT Shop là 50%, chuỗi đã **thất thoát trực tiếp 7,588,000 VNĐ** biên lợi nhuận ròng (mất thêm 35% giá trị niêm yết). Đây là dấu hiệu cảnh báo đỏ về nguy cơ gian lận nội bộ thu ngân, áp nhầm mã voucher đặc quyền hoặc lỗi kiểm soát quyền phê duyệt trên hệ thống POS.
4. **Doanh thu ảo từ trùng lặp dữ liệu `ERR_01` (141.41 triệu VNĐ):**
   - 5 đơn hàng lặp lại 100% các trường thông tin nếu không có cơ chế de-duplicate sẽ phóng đại doanh thu sổ sách thêm **141,407,500 VNĐ**, dẫn đến quyết định kinh doanh sai lầm của cấp điều hành.

---

### Nhận định 3: Cơ cấu danh mục sản phẩm & Sự phân hóa hiệu suất theo Vùng miền / Hạng cửa hàng

![Biểu đồ cơ cấu ngành hàng và vùng miền](chart_3_category_region_revenue.png)

Kết quả phân tích từ Bảng 5, Bảng 6 và Biểu đồ 3 cung cấp định hướng chiến lược cho công tác quản trị danh mục và tối ưu mạng lưới bán lẻ:

1. **"Cặp đôi chủ lực" Laptop & Điện thoại chiếm trọn 70.56% doanh thu chuỗi:**
   - **Laptop:** Đạt **1,941,812,500 VNĐ** (chiếm 35.33% doanh thu, sản lượng 112 máy, AOV đạt 25.89 triệu VNĐ).
   - **Điện thoại:** Đạt **1,936,504,000 VNĐ** (chiếm 35.23% doanh thu, sản lượng 83 máy). Điện thoại là ngành hàng có AOV kỷ lục toàn hệ thống: **33,388,000 VNĐ/đơn** (chủ yếu đóng góp từ các dòng flagship như iPhone 15 Pro Max 256GB và Samsung Galaxy S24 Ultra).
   - Tablet đóng vai trò gối đầu vững chắc với **1.018 tỷ VNĐ** (18.52%). Gia dụng và Phụ kiện tuy chỉ chiếm khoảng 10.9% doanh thu nhưng lại có tổng sản lượng bán ra lớn nhất (211 sản phẩm), giữ vai trò tối quan trọng trong việc thu hút lượt khách (foot-traffic) và cải thiện biên lợi nhuận gộp.
2. **Phân hóa hiệu suất theo Hạng cửa hàng: Mô hình Flagship áp đảo:**
   - **Cửa hàng Flagship (Hạng 1):** Chỉ chiếm tỷ lệ nhất định về số lượng điểm bán nhưng đem lại tới **2,557,685,500 VNĐ** (chiếm **46.53%** doanh thu toàn chuỗi), sản lượng đạt 214 sản phẩm. Khách hàng luôn chọn cửa hàng Flagship đặt tại các trục đường lớn để mua sắm thiết bị đắt tiền.
   - **Cửa hàng Mini (Hạng 2) và Standard (Hạng 3):** Đạt doanh thu tương đương nhau (**1.479 tỷ VNĐ - 26.91%** và **1.460 tỷ VNĐ - 26.56%**). Mô hình Mini chứng minh hiệu quả thâm nhập tốt vào các khu dân cư vệ tinh và tỉnh lẻ với chi phí mặt bằng thấp.
3. **Phân bổ địa lý: Miền Nam và Miền Trung dẫn dắt thị trường:**
   - **Miền Nam** (1.284 tỷ VNĐ - 23.36%) và **Miền Trung** (1.232 tỷ VNĐ - 22.41%) là hai thị trường tiêu thụ mạnh nhất cả nước.
   - Đáng chú ý tại Miền Trung, doanh số ngành hàng Điện thoại đạt kỷ lục **516.9 triệu VNĐ** (vượt cả Miền Nam đạt 474.9 triệu VNĐ). Trong khi đó, **Miền Tây** và **Tây Nguyên** đang tăng trưởng rất tích cực ở phân khúc Laptop và Tablet phục vụ nhu cầu học tập và làm việc từ xa.

---

## PHẦN 3: KHUYẾN NGHỊ HÀNH ĐỘNG CHO BAN ĐIỀU HÀNH FPT RETAIL

Nhằm bịt kín các lỗ hổng quản trị dữ liệu, thu hồi dòng tiền bị treo và tối ưu hóa tỷ suất sinh lời đa kênh, nhóm phân tích đề xuất Kế hoạch hành động cụ thể gồm 3 nhóm giải pháp trọng tâm:

| Thứ tự ưu tiên & Thời hạn | Giải pháp & Hạng mục triển khai chi tiết | Nguồn lực chủ trì & Phối hợp | Tác động tài chính & Quản trị kỳ vọng |
| :--- | :--- | :--- | :--- |
| **Ưu tiên P1 (Khẩn cấp)**<br>*Triển khai ngay: 1 - 2 tuần* | **1. Thiết lập Validation Gate chặn lỗi khóa ngoại & thiếu Customer_ID trên hệ sinh thái POS/OMS:**<br>• Cài đặt chặn cứng (*Hard-block*) tại giao diện bán hàng: Trường `Customer_ID` không được phép `null`. Bắt buộc nhập SĐT khách hàng để tra cứu hoặc tạo mới mã định danh trước khi in hóa đơn.<br>• Kiểm tra ràng buộc tham chiếu tự động (*Foreign Key Check*): Hệ thống POS chỉ cho phép tạo đơn với các `Store_ID` đang kích hoạt trong bảng Master. Chặn ngay lập tức các mã test/lỗi như `FPT_990`, `FPT_992`. | • **Đội ngũ Data Engineering & IT vận hành POS/OMS** (Chủ trì kỹ thuật)<br>• Khối Vận hành Bán lẻ cửa hàng (Tuân thủ quy trình) | • **Giải phóng ngay 30,386,500 VNĐ** doanh thu bị treo hạch toán để phân bổ chuẩn xác vào P&L chi nhánh.<br>• **Bảo vệ 173,781,500 VNĐ** doanh thu không bị "mất dấu" khách hàng, đảm bảo 100% quyền lợi bảo hành điện tử chính hãng. |
| **Ưu tiên P1 (Khẩn cấp)**<br>*Triển khai ngay: 1 - 2 tuần* | **2. Cấu hình ngưỡng phê duyệt tự động chiết khấu (*Approval Workflow*) trên POS:**<br>• Khóa cứng quyền nhân viên thu ngân/cửa hàng trưởng tự ý áp chiết khấu > 50%.<br>• Thiết lập quy trình phê duyệt đa tầng: Chiết khấu từ 15% - 50% yêu cầu OTP phê duyệt của Giám đốc Vùng; Chiết khấu > 50% phải được phê duyệt điện tử từ Giám đốc Khối Bán lẻ kèm lý do thanh lý hàng trưng bày/cấn móp.<br>• Kích hoạt cảnh báo tự động về hòm thư Kiểm soát nội bộ khi xuất hiện đơn chiết khấu dị biệt. | • **Ban Kiểm soát Nội bộ & Thanh tra tài chính** (Chủ trì giám sát)<br>• Phòng Công nghệ Thông tin (Cấu hình workflow trên ERP) | • **Ngăn chặn ngay nguy cơ thất thoát tối thiểu 7,588,000 VNĐ** trên mỗi cụm giao dịch ngoại lai.<br>• Triệt tiêu hoàn toàn rủi ro gian lận nhân viên cấu kết trục lợi mã giảm giá hoặc bán phá giá dưới giá vốn. |
| **Ưu tiên P2 (Trung hạn)**<br>*Triển khai: 1 - 2 tháng* | **3. Tái phân bổ ngân sách khuyến mãi và tối ưu hóa danh mục kênh số (Shopee_Mall vs Telesales):**<br>• **Với Shopee_Mall:** Giảm bớt voucher giảm giá trực tiếp (*Direct Discount*), chuyển dịch sang hình thức tặng quà phụ kiện (AOV phụ kiện 3.36 triệu VNĐ, biên lãi cao) hoặc voucher cho đơn hàng kế tiếp. Thiết lập danh mục độc quyền chỉ bán các dòng máy tầm trung và phụ kiện trên sàn để tránh kéo tụt AOV.<br>• **Với Telesales:** Tăng cường ngân sách hoa hồng và data lead chất lượng cho điện thoại viên, tập trung tư vấn chốt đơn các sản phẩm AOV cao (Laptop, Điện thoại Flagship) vì kênh này có tỷ lệ chiết khấu kỷ luật nhất (4.84%). | • **Bộ phận Quản trị Kênh số (E-commerce & Telesales)** (Chủ trì)<br>• Bộ phận Trade Marketing & Quản trị Ngành hàng | • Giảm tỷ lệ chiết khấu trọng số của Shopee_Mall từ **5.21% xuống mức trung bình 4.5%**, giúp bảo toàn thêm khoảng **0.7% biên lợi nhuận ròng** (tương đương tiết kiệm hàng trăm triệu đồng chi phí khuyến mãi mỗi quý).<br>• Tăng tỷ trọng doanh thu Telesales thêm 3 - 5%. |
| **Ưu tiên P3 (Dài hạn)**<br>*Triển khai: 3 - 6 tháng* | **4. Đồng bộ hóa Kho dữ liệu khách hàng tập trung (Customer 360 Data Warehouse):**<br>• Hợp nhất định danh khách hàng đa kênh (POS, Online Web, Telesales, Shopee) qua SĐT và CCCD/Email vào hệ thống CDP (Customer Data Platform).<br>• Tích hợp thuật toán AI Agent tự động làm sạch và deduping giao dịch theo thời gian thực (Real-time de-duplication), ngăn chặn triệt để hiện tượng ghi nhận trùng lặp doanh thu ảo (`ERR_01`). | • **Đội ngũ Data Architecture & Data Science** (Chủ trì)<br>• Khối Chăm sóc Khách hàng & Loyalty Marketing | • Xây dựng chân dung khách hàng 360 độ hoàn chỉnh, tăng tỷ lệ quay lại mua hàng (*Repeat Purchase Rate*) lên 15 - 20%.<br>• Loại bỏ hoàn toàn rủi ro doanh thu ảo **141,407,500 VNĐ**, đảm bảo tính chuẩn xác cho báo cáo tài chính của tập đoàn. |

---

## KẾT LUẬN

Dự án kiểm định dữ liệu tự động cho Hệ thống Bán lẻ FPT Shop đã chứng minh sức mạnh của việc kết hợp giữa **Quy tắc Quản trị dữ liệu chuẩn mực** và **Năng lực Phân tích định lượng của AI Agent**. Bằng cách phát hiện, phân loại chính xác 25 bản ghi ngoại lai và làm sạch 340 bản ghi giao dịch, doanh nghiệp không chỉ bảo vệ được tính toàn vẹn của sổ sách tài chính mà còn phát hiện ra những cơ hội chiến lược để tái cấu trúc kênh bán và tối ưu hóa dòng tiền.

Kính trình Ban Điều hành FPT Retail xem xét phê duyệt các khuyến nghị hành động nêu trên để triển khai đồng bộ trên toàn hệ thống trong Quý tới.

---
*Báo cáo được khởi tạo tự động từ đường ống xử lý dữ liệu chuẩn hóa `milestone3_quarantine_pipeline.py`.*
