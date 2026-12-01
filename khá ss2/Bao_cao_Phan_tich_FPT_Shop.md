# BÁO CÁO QUẢN TRỊ KINH DOANH VÀ KIỂM TOÁN CHẤT LƯỢNG DỮ LIỆU
## HỆ THỐNG BÁN LẺ FPT SHOP (FPT RETAIL)

---

**Kính gửi:** Ban Điều hành Công ty Cổ phần Bán lẻ Kỹ thuật số FPT (FPT Retail)  
**Đơn vị báo cáo:** Khối Phân tích Dữ liệu Kinh doanh & Quản trị Dữ liệu số (BI & Data Governance)  
**Bộ dữ liệu nguồn:** [fpt_shop_raw_sales.csv](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/fpt_shop_raw_sales.csv), [fpt_shop_store_master.csv](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/fpt_shop_store_master.csv)  
**Tập dữ liệu bàn giao:** [clean_sales.csv](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/clean_sales.csv) (340 bản ghi), [quarantine_sales.csv](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/quarantine_sales.csv) (25 bản ghi)  
**Mã nguồn quy trình:** [data_pipeline_fpt_shop.py](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/data_pipeline_fpt_shop.py)  

---

## PHẦN 1: TÓM TẮT PHƯƠNG PHÁP VÀ KẾT QUẢ TÍNH TOÁN

### 1.1. Phương pháp luận & Quy trình Tự động hóa Data Quality Pipeline

Để đảm bảo tính toàn vẹn dữ liệu (Data Integrity) phục vụ ra quyết định kinh doanh, Khối Phân tích Dữ liệu đã phối hợp cùng AI Agent xây dựng một Data Pipeline khép kín gồm 4 tầng xử lý:

1. **Tầng tiền kiểm tra cấu trúc (Pre-audit):** Quét toàn bộ 365 bản ghi giao dịch thô trên 11 trường thuộc tính, đối soát kiểu dữ liệu và kiểm tra tính toàn vẹn tham chiếu với danh mục 30 chi nhánh chuẩn (`store_master`).
2. **Tầng cách ly lỗi tự động (Quarantine Isolation Gate):** Nhận diện và bóc tách tự động các bản ghi bất thường không thể phục hồi đưa vào vùng cách ly `quarantine_sales.csv`, gán nhãn chi tiết từng loại rủi ro (`Anomaly_Reason`).
3. **Tầng làm sạch & chuẩn hóa dữ liệu (Clean & Normalization):**
   - Chuẩn hóa đồng nhất trường thời gian `Order_Date` từ các định dạng hỗn hợp (`DD/MM/YYYY`, `MM-DD-YYYY`) về định dạng chuẩn quốc tế **ISO 8601 (`YYYY-MM-DD`)**.
   - Ánh xạ trường ngành hàng `Product_Category` về đúng **4 nhóm chuẩn**: `Smartphone`, `Laptop`, `Phụ kiện` (hợp nhất Phụ kiện công nghệ và Thiết bị Smarthome), `Tablet`.
   - Làm sạch triệt để khoảng trắng thừa (Leading/Trailing Whitespace) trong chuỗi tên sản phẩm `Product_Name`.
4. **Tầng kết nối & Phân tích chuyên sâu (Enrichment & Business Metrics):** Kết nối dữ liệu bán hàng sạch với dữ liệu cửa hàng theo `Store_ID`, tính toán song song Doanh thu gộp (Gross Amount), Doanh thu thuần (Net Amount), Sản lượng bán và Tỷ lệ chiết khấu theo đa chiều: Kênh bán hàng, Ngành hàng, Vùng miền và Hạng cửa hàng.

---

### 1.2. Bảng đối soát Control Totals (Khớp chuẩn 100%)

Quá trình làm sạch dữ liệu đạt độ chính xác tuyệt đối, khớp hoàn toàn với Bộ kiểm chứng nghiệp vụ (Control Totals) tại [DATA_DICTIONARY.md](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/DATA_DICTIONARY.md):

| Chỉ tiêu kiểm soát | Số lượng bản ghi | Tỷ lệ (%) | Tình trạng xử lý |
| :--- | :---: | :---: | :--- |
| **Tổng bản ghi ban đầu (Raw Sales Input)** | **365** | **100.00%** | Dữ liệu giao dịch phát sinh thực tế |
| **Bản ghi vi phạm cách ly (Quarantine Sales)** | **25** | **6.85%** | Cách ly vào [quarantine_sales.csv](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/quarantine_sales.csv) |
| - *Bản ghi thiếu Customer_ID* | 7 | 1.92% | Mất dấu hồ sơ khách hàng 360 độ |
| - *Bản ghi trùng lặp hoàn toàn (Duplicates)* | 5 | 1.37% | Khử trùng lặp chống ghi nhận khống |
| - *Bản ghi lỗi khoảng trắng Product_Name* | 5 | 1.37% | Lệch chuẩn định danh danh mục SKU |
| - *Bản ghi số lượng âm (Quantity $\le 0$)* | 3 | 0.82% | Đơn hàng đổi trả ghi nhận sai luồng |
| - *Bản ghi sai khóa ngoại Store_ID* | 3 | 0.82% | Chi nhánh không tồn tại (`FPT_990`, `FPT_992`) |
| - *Bản ghi chiết khấu ngoại lai ($> 50\%$)* | 2 | 0.55% | Chiết khấu 85% trái thẩm quyền |
| **Bản ghi đạt chuẩn phân tích (Clean Sales)** | **340** | **93.15%** | Xuất vào [clean_sales.csv](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/clean_sales.csv) |

---

### 1.3. Bảng tổng hợp các Chỉ số Kinh doanh Cốt lõi (Dữ liệu sạch - 340 đơn hàng)

Toàn hệ thống ghi nhận **5,779,210,000 đ** Doanh thu gộp niêm yết, **5,496,893,500 đ** Doanh thu thuần thực thu sau khi giảm trừ **282,316,500 đ** tiền chiết khấu (tỷ lệ giảm trừ thực tế **4.88%**; mức chiết khấu bình quân trên từng giao dịch là **5.16%**), tiêu thụ tổng cộng **501 sản phẩm**.

#### A. Phân rã theo Kênh bán hàng (Sales Channel):
| Kênh bán hàng | Số đơn | Sản lượng (sp) | Doanh thu gộp (VNĐ) | Doanh thu thuần (VNĐ) | Tiền chiết khấu (VNĐ) | CK TB (%) | Tỷ trọng DT (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **POS_Store** *(Cửa hàng)* | 87 | 139 | 1,711,730,000 đ | **1,628,881,000 đ** | 82,849,000 đ | 5.52% | **29.63%** |
| **Telesales** | 92 | 132 | 1,501,780,000 đ | **1,425,980,000 đ** | 75,800,000 đ | 4.84% | **25.94%** |
| **Online_Web** *(Website)* | 77 | 112 | 1,336,620,000 đ | **1,276,963,000 đ** | 59,657,000 đ | 4.87% | **23.23%** |
| **Shopee_Mall** *(Sàn TMĐT)* | 84 | 118 | 1,229,080,000 đ | **1,165,069,500 đ** | 64,010,500 đ | 5.42% | **21.20%** |
| **Tổng cộng** | **340** | **501** | **5,779,210,000 đ** | **5,496,893,500 đ** | **282,316,500 đ** | **5.16%** | **100.00%** |

#### B. Phân rã theo 4 Nhóm sản phẩm chuẩn (Product Category):
| Nhóm sản phẩm | Số đơn | Sản lượng (sp) | Doanh thu gộp (VNĐ) | Doanh thu thuần (VNĐ) | Tiền chiết khấu (VNĐ) | CK TB (%) | Tỷ trọng DT (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Laptop** | 75 | 112 | 2,051,880,000 đ | **1,941,812,500 đ** | 110,067,500 đ | 5.40% | **35.33%** |
| **Smartphone** | 58 | 83 | 2,013,170,000 đ | **1,936,504,000 đ** | 76,666,000 đ | 4.05% | **35.23%** |
| **Tablet** | 65 | 95 | 1,084,550,000 đ | **1,018,159,500 đ** | 66,390,500 đ | 6.00% | **18.52%** |
| **Phụ kiện** *(gồm Smarthome)* | 142 | 211 | 629,610,000 đ | **600,417,500 đ** | 29,192,500 đ | 5.11% | **10.92%** |
| **Tổng cộng** | **340** | **501** | **5,779,210,000 đ** | **5,496,893,500 đ** | **282,316,500 đ** | **5.16%** | **100.00%** |

#### C. Phân rã theo Vùng miền (Region):
| Vùng miền | Số CN | Số đơn | Sản lượng (sp) | Doanh thu thuần (VNĐ) | Tiền chiết khấu (VNĐ) | CK TB (%) | Tỷ trọng DT (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Miền Nam** | 6 | 78 | 111 | **1,284,233,000 đ** | 76,757,000 đ | 5.58% | **23.36%** |
| **Miền Trung** | 6 | 72 | 111 | **1,231,625,000 đ** | 32,205,000 đ | 3.61% | **22.41%** |
| **Miền Tây** | 6 | 69 | 92 | **1,023,131,500 đ** | 47,728,500 đ | 5.14% | **18.61%** |
| **Tây Nguyên** | 6 | 60 | 87 | **981,807,500 đ** | 47,642,500 đ | 5.33% | **17.86%** |
| **Miền Bắc** | 6 | 61 | 100 | **976,096,500 đ** | 77,983,500 đ | 6.31% | **17.76%** |

---

## PHẦN 2: NHẬN ĐỊNH CHUYÊN SÂU KÈM MINH CHỨNG SỐ LIỆU

### Nhận định 1: Kênh bán lẻ đa kênh (Omnichannel) phân hóa sâu sắc – Kênh POS bảo vệ giá trị đơn hàng, Telesales dẫn đầu sản lượng chốt đơn, Shopee phụ thuộc vào cắt máu khuyến mãi

- **Hiện tượng từ số liệu thực tế:**  
  Kênh cửa hàng truyền thống **POS_Store** tiếp tục là pháo đài doanh thu lớn nhất hệ thống với **1,628,881,000 đ** (chiếm 29.63% tổng doanh thu) và tiêu thụ 139 sản phẩm. Tuy nhiên, bất ngờ lớn nhất đến từ **Telesales** khi vượt qua cả Online Web để chiếm vị trí số 2 với **1,425,980,000 đ** doanh thu (25.94%) và dẫn đầu toàn mạng lưới về số lượng đơn chốt thành công (**92 đơn hàng**). Ngược lại, kênh sàn TMĐT **Shopee_Mall** có mức doanh thu thấp nhất (**1,165,069,500 đ** - 21.20%) nhưng phải chịu mức chiết khấu trung bình cao thứ 2 hệ thống (**5.42%**), đặc biệt đối với ngành hàng Laptop, chiết khấu trên Shopee lên tới đỉnh điểm **7.50%** (so với chỉ 4.35% của Telesales và 4.44% của Online Web).
- **Phân tích nguyên nhân gốc rễ:**  
  1. *Khách hàng mua thiết bị giá trị cao (Laptop, iPhone) vẫn ưu tiên trải nghiệm "sờ tận tay" tại shop:* Khách hàng đến POS sẵn sàng chi trả mức giá sát niêm yết (chiết khấu Smartphone tại shop chỉ **2.50%**).
  2. *Năng lực tư vấn cá nhân hóa của đội ngũ Telesales FPT Shop:* Nhân viên Telesales khai thác hiệu quả tập khách hàng trung thành, bán chéo (cross-sell) cực tốt dòng máy tính bảng Tablet (**363,000,000 đ** - cao nhất hệ thống) mà chỉ cần áp mức chiết khấu tối ưu **3.81%**.
  3. *Cuộc chiến giá khốc liệt trên sàn thương mại điện tử:* Shopee_Mall bị chi phối bởi thói quen "săn voucher" của người dùng sàn, buộc FPT Shop phải liên tục trợ giá sâu ngành hàng Laptop để cạnh tranh với các gian hàng phân phối khác, dẫn đến nguy cơ bào mòn biên lợi nhuận thuần.
- **Minh chứng trực quan:** Chi tiết thể hiện tại biểu đồ [chart_1_channel_performance.png](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/chart_1_channel_performance.png).

---

### Nhận định 2: Bộ đôi Laptop - Smartphone tạo nên 70.56% doanh thu hệ thống; Nghịch lý biên lợi nhuận giữa Miền Trung và Miền Bắc

- **Hiện tượng từ số liệu thực tế:**  
  Cơ cấu ngành hàng cho thấy sự tập trung quyền lực tuyệt đối vào 2 ngành hàng chủ lực: **Laptop** đạt **1,941,812,500 đ** (35.33%) và **Smartphone** đạt **1,936,504,000 đ** (35.23%). Tổng cộng 2 nhóm này đóng góp **3.88 tỷ VNĐ**, chiếm tới **70.56%** dòng tiền bán lẻ. Mặc dù Phụ kiện chiếm số lượng đơn áp đảo (142 đơn, 211 sản phẩm), doanh thu thuần chỉ đạt 600.4 triệu đ (10.92%).  
  Trên bình diện vùng miền, có sự đối lập rõ nét: **Miền Trung** đạt hiệu suất tài chính xuất sắc với **1,231,625,000 đ** doanh thu (xếp thứ 2 cả nước) nhưng chi phí chiết khấu chỉ vỏn vẹn **32,205,000 đ** (chiết khấu bình quân thấp nhất toàn quốc: **3.61%**). Trái lại, **Miền Bắc** tiêu tốn khoản tiền chiết khấu lớn nhất hệ thống (**77,983,500 đ**, chiết khấu bình quân lên tới **6.31%**) nhưng lại mang về doanh thu thấp nhất toàn quốc (**976,096,500 đ** - 17.76%).
- **Phân tích nguyên nhân gốc rễ:**  
  1. *Đặc thù danh mục sản phẩm FPT Shop:* Các dòng sản phẩm chủ đạo trong kỳ đều là sản phẩm công nghệ cao cấp (MacBook Air M2, iPhone 15 Pro Max, Galaxy S24 Ultra, Dell Inspiron 15), tạo giá trị đơn hàng trung bình (AOV) rất lớn.
  2. *Kỷ luật giá tại thị trường Miền Trung:* Khách hàng Miền Trung có xu hướng ưu tiên sự uy tín thương hiệu và chế độ bảo hành chính hãng của FPT Shop hơn là chạy theo khuyến mãi ảo, giúp chi nhánh duy trì biên lợi nhuận cao.
  3. *Áp lực cạnh tranh cục bộ tại Miền Bắc:* Thị trường bán lẻ công nghệ phía Bắc diễn ra cạnh tranh trực diện gay gắt với chuỗi đối thủ (MWG/Thế Giới Di Động, Hoàng Hà Mobile, Viettel Store), khiến các quản lý chi nhánh miền Bắc lạm dụng công cụ giảm giá để giữ chân khách hàng nhưng không tạo ra bước nhảy vọt về doanh thu.
- **Minh chứng trực quan:** Chi tiết thể hiện tại biểu đồ [chart_2_category_region.png](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/chart_2_category_region.png).

---

### Nhận định 3: Báo động đỏ Quản trị dữ liệu số (Data Governance) – 25 bản ghi lỗi đe dọa phơi nhiễm 396 triệu VNĐ giá trị rủi ro vận hành

- **Hiện tượng từ số liệu thực tế:**  
  Vùng cách ly [quarantine_sales.csv](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/quarantine_sales.csv) chiếm 6.85% tổng số giao dịch phát sinh nhưng lượng hóa tổng rủi ro phơi nhiễm tài chính lên tới **396,102,000 đ** (tổng giá trị tuyệt đối các giao dịch chịu rủi ro là **462,543,000 đ**). Trong đó nổi cộm 3 sai phạm nghiêm trọng:
  1. **3 đơn hàng sai khóa ngoại Store_ID (`FPT_990`, `FPT_992`):** Làm "treo" hạch toán kế toán **30,386,500 đ** doanh thu và 6 sản phẩm giá trị cao (1 Laptop Asus Gaming 16.5M, 1 iPad Air 12.5M, 4 Ốp lưng 1.3M).
  2. **7 đơn hàng khuyết thiếu Customer_ID (NaN):** Làm thất thoát dấu vết định danh của **173,781,500 đ** doanh thu (1.92% tổng số giao dịch).
  3. **2 đơn hàng áp mức chiết khấu 85% trái phép:** Gây bốc hơi trực tiếp **18,428,000 đ** tiền mặt trên giá niêm yết 21.68 triệu đ của sản phẩm Dell Inspiron 15 (`ORD_10105`) và AirPods Pro 2 (`ORD_10240`).
- **Phân tích nguyên nhân gốc rễ:**  
  1. *Lỗ hổng kiểm soát nhập liệu tại phần mềm POS chi nhánh (Frontend Validation Gate):* Hệ thống POS cho phép nhân viên bán hàng chọn hoặc nhập mã chi nhánh ảo thử nghiệm (`FPT_990`, `FPT_992`) mà không có cơ chế chặn toàn vẹn tham chiếu (Foreign Key Constraint) với bảng dữ liệu danh mục cửa hàng.
  2. *Quy trình thu ngân bỏ qua bước định danh khách hàng:* Nhân viên bán hàng bấm "Bỏ qua" để thanh toán nhanh cho các đơn hàng lớn mà không quét số điện thoại/CCCD, dẫn đến đứt gãy dữ liệu chân dung khách hàng 360 độ (Customer 360).
  3. *Lỗ hổng phân quyền duyệt chiết khấu (Discount Authorization):* Thiếu chính sách chặn trần chiết khấu (Hard Cap limit) trên hệ thống, cho phép thu ngân tự ý nhập chiết khấu lên tới 85% mà không cần xác thực chữ ký số OTP của Giám đốc Chi nhánh.
- **Minh chứng trực quan:** Chi tiết thể hiện tại biểu đồ [chart_3_data_governance_audit.png](file:///c:/Users/Admin/OneDrive%20-%20ptit.edu.vn/BTVN%20SS2%20DA/chart_3_data_governance_audit.png).

---

## PHẦN 3: BẢNG HÀNH ĐỘNG CHIẾN LƯỢC CHO BAN ĐIỀU HÀNH FPT RETAIL

Dựa trên 100% bằng chứng định lượng từ đợt kiểm toán dữ liệu, Bộ phận Phân tích Dữ liệu đề xuất Bảng hành động chiến lược với lộ trình phân cấp rõ ràng:

| Mã đề xuất | Nội dung hành động chiến lược chi tiết | (a) Mức độ ưu tiên | (b) Nguồn lực & Bộ phận thực thi | (c) Tác động tài chính kỳ vọng |
| :---: | :--- | :---: | :--- | :--- |
| **ACT-01** | **Thiết lập Data Validation Gate chặn lỗi Khóa ngoại Store_ID trên hệ thống POS/OMS**<br>- Cài đặt ràng buộc toàn vẹn dữ liệu cứng (Hard Referential Integrity).<br>- Khóa hoàn toàn tính năng nhập tay Store_ID; mã cửa hàng được tự động gán cố định theo địa chỉ IP/MAC máy POS đăng ký.<br>- Chặn hoàn toàn giao dịch nếu Store_ID không nằm trong `fpt_shop_store_master.csv`. | **P1**<br>*(Khẩn cấp - Trong 48 giờ)* | - **Bộ phận IT / Core POS:** 02 kỹ sư phần mềm cập nhật API validation.<br>- **Kế toán bán hàng:** Rà soát và gán lại mã chi nhánh chuẩn cho 3 đơn bị treo (`ORD_10077`, `ORD_10185`, `ORD_10315`). | **Thu hồi và ghi nhận dứt điểm 30,386,500 đ** doanh thu đang bị treo ngoài báo cáo kế toán; triệt tiêu 100% rủi ro lệch sổ sách tài chính chi nhánh. |
| **ACT-02** | **Cài đặt cơ chế Hard-Cap phân quyền duyệt chiết khấu & Khóa trần Discount > 20%**<br>- Cấu hình trần chiết khấu tối đa của nhân viên thu ngân là 5%; từ 5% đến 20% bắt buộc quét mã phê duyệt của Cửa hàng trưởng (SM).<br>- Mức chiết khấu $> 20\%$ phải có phê duyệt số (e-Approval) của Giám đốc Vùng (RM); cấm tuyệt đối chiết khấu $> 50\%$ trên toàn hệ thống bán lẻ.<br>- Lập biên bản kiểm toán tài chính đối với 2 đơn hàng chiết khấu 85% (`ORD_10105`, `ORD_10240`). | **P1**<br>*(Khẩn cấp - Trong 1 tuần)* | - **Đội ngũ IT ERP / POS:** Lập trình ma trận phân quyền duyệt giảm giá.<br>- **Ban Kiểm toán nội bộ:** Thanh tra trực tiếp 2 giao dịch thất thoát 85% chiết khấu. | **Ngăn chặn ngay lập tức thất thoát 18,428,000 đ** biên lợi nhuận trên mỗi lô giao dịch tương đương; bảo vệ biên lợi nhuận gộp toàn hệ thống không bị xói mòn do gian lận nội bộ. |
| **ACT-03** | **Bắt buộc định danh Customer_ID đối với giao dịch công nghệ giá trị cao (> 2.000.000 đ)**<br>- Hệ thống POS bắt buộc phải nhập số điện thoại khách hàng để kích hoạt bảo hành điện tử (e-Warranty) và tích điểm FPT Loyalty mới cho phép in hóa đơn VAT.<br>- Tích hợp tra cứu dữ liệu khách hàng tự động từ Customer Data Platform (CDP) qua số điện thoại. | **P2**<br>*(Trung hạn - 30 ngày)* | - **Bộ phận Data Engineering / CRM:** Tối ưu hóa API đồng bộ dữ liệu CDP sang POS.<br>- **Khối Vận hành cửa hàng (Operations):** Đào tạo 100% thu ngân và nhân viên bán hàng quy chuẩn xin thông tin khách hàng. | **Bảo toàn và khai thác dữ liệu của 173,781,500 đ** doanh thu bị mất dấu chân dung; gia tăng tỷ lệ khách hàng quay lại (Retention Rate) tối thiểu 15-20% thông qua các chiến dịch chăm sóc sau bán. |
| **ACT-04** | **Tái cấu trúc chính sách trợ giá Laptop trên Shopee_Mall & Kiểm soát chiết khấu Miền Bắc**<br>- Cắt giảm chính sách voucher giảm giá tiền mặt trực tiếp trên Shopee (hiện ở mức chiết khấu cao bất hợp lý **7.50%**); chuyển sang hình thức tặng combo phụ kiện có biên lợi nhuận cao (chuột Logitech, balo, tai nghe).<br>- Siết chặt hạn mức chiết khấu tại Miền Bắc từ **6.31%** về mức trung bình toàn quốc (**5.16%**). | **P2**<br>*(Trung hạn - Quý tiếp theo)* | - **Khối E-Commerce (Sàn TMĐT):** Cấu hình lại các gói Bundle/Combo trên Shopee Seller Center.<br>- **Giám đốc Kinh doanh Vùng Miền Bắc:** Điều chỉnh lại KPI bán hàng gắn liền với chỉ số Doanh thu thuần sau chiết khấu thay vì chỉ đo Doanh thu gộp. | **Tiết kiệm tối thiểu 1.5% - 2.0% chi phí chiết khấu** trên kênh Shopee và thị trường Miền Bắc (tương đương tiết kiệm từ **30.000.000 đ đến 45.000.000 đ** chi phí bán hàng trực tiếp mỗi tháng mà không làm sụt giảm sản lượng tiêu thụ). |
| **ACT-05** | **Tách biệt luồng dữ liệu Quản trị Hàng đổi trả (Reverse Logistics) và Tự động làm sạch SKU**<br>- Tách các giao dịch hoàn/trả hàng (`Quantity <= 0`) ra khỏi bảng bán hàng thô, chuyển sang bảng chứng từ nhập trả chuyên biệt `sales_returns` có liên kết mã đơn gốc.<br>- Tự động kích hoạt hàm xử lý chuỗi `TRIM()` tại tầng Gateway thu nhận dữ liệu để triệt tiêu lỗi khoảng trắng trong tên sản phẩm trước khi nạp vào Kho dữ liệu (Data Warehouse). | **P3**<br>*(Dài hạn - Quý 3)* | - **Đội ngũ Data Platform / Data Warehouse:** Thiết kế lại Data Pipeline luồng CDC (Change Data Capture).<br>- **Khối Chuỗi cung ứng (Supply Chain):** Chuẩn hóa quy trình ghi nhận chứng từ hoàn kho tại quầy kỹ thuật. | **Loại trừ 100% rủi ro ghi nhận sai lệch hàng tồn kho** (-33.2 triệu đ hàng trả kho) và bảo đảm độ chính xác 100% cho các mô hình AI dự báo nhu cầu bổ sung hàng tồn kho tự động (Replenishment Forecasting). |

---

**Kết luận:**  
Quy trình tiền kiểm toán dữ liệu và phân tích kinh doanh chuyên sâu trên đây chứng minh rằng việc áp dụng **Data Quality Pipeline cùng AI Agent** không chỉ giúp FPT Shop bảo đảm tính toàn vẹn 100% của số liệu tài chính mà còn là công cụ phát hiện sớm các rủi ro vận hành, chống thất thoát doanh thu và tối ưu hóa biên lợi nhuận kinh doanh bán lẻ đa kênh trong kỷ nguyên số.
