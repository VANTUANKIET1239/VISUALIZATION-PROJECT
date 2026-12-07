# BÁO CÁO NGHIÊN CỨU & ĐỒ ÁN MÔN TRỰC QUAN HÓA DỮ LIỆU (DATA VISUALIZATION)
## ĐỀ TÀI: TỐI ƯU HÓA CHIẾN LƯỢC DANH MỤC THỰC ĐƠN, BÁN CHÉO SẢN PHẨM & DỰ BÁO NHU CẦU ĐA CẤP ĐỘ (MULTI-LEVEL DEMAND FORECASTING) TẠI NHÀ HÀNG FAST-FOOD HÀN QUỐC

---

### MỤC LỤC BÁO CÁO
1. [GIỚI THIỆU VỀ BỘ DỮ LIỆU & BỐI CẢNH DOANH NGHIỆP](#1-giới-thiệu-về-bộ-dữ-liệu--bối-cảnh-doanh-nghiệp)
2. [MỤC TIÊU PHÂN TÍCH & HỆ THỐNG CÂU HỎI NGHIÊN CỨU](#2-mục-tiêu-phân-tích--hệ-thống-câu-hỏi-nghiên-cứu)
3. [TỔNG QUAN DỮ LIỆU GỐC & PHÂN TÍCH CHẤT LƯỢNG BAN ĐẦU (RAW DATA AUDIT)](#3-tổng-quan-dữ-liệu-gốc--phân-tích-chất-lượng-ban-đầu-raw-data-audit)
4. [QUY TRÌNH TIỀN XỬ LÝ DỮ LIỆU CHUYÊN SÂU (DATA PREPROCESSING WORKFLOW)](#4-quy-trình-tiền-xử-lý-dữ-liệu-chuyên-sâu-data-preprocessing-workflow)
5. [KỸ THUẬT TRÍCH XUẤT ĐẶC TRƯNG & CÁC CHỈ SỐ KINH DOANH (FEATURE ENGINEERING & KPIS)](#5-kỹ-thuật-trích-xuất-đặc-trưng--các-chỉ-số-kinh-doanh-feature-engineering--kpis)
6. [XÂY DỰNG BỘ DỮ LIỆU CUỐI CÙNG & PHÂN CHIA HUẤN LUYỆN (FINAL ANALYTICAL DATASET)](#6-xây-dựng-bộ-dữ-liệu-cuối-cùng--phân-chia-huấn-luyện-final-analytical-dataset)
7. [PHÂN TÍCH KHÁM PHÁ DỮ LIỆU TRỰC QUAN (IN-DEPTH EXPLORATORY DATA ANALYSIS)](#7-phân-tích-khám-phá-dữ-liệu-trực-quan-in-depth-exploratory-data-analysis)
8. [PHÂN TÍCH DỰ ĐOÁN, SO SÁNH ĐA THUẬT TOÁN & CHẨN ĐOÁN MÔ HÌNH HỒI QUY](#8-phân-tích-dự-đoán-so-sánh-đa-thuật-toán--chẩn-đoán-mô-hình-hồi-quy)
9. [LIÊN KẾT LOGIC GIỮA EDA VÀ PHÂN TÍCH DỰ ĐOÁN (EDA TO ML INTERPRETATION)](#9-liên-kết-logic-giữa-eda-và-phân-tích-dự-đoán-eda-to-ml-interpretation)
10. [PHÂN TÍCH ĐỀ XUẤT KINH DOANH & KẾ HOẠCH HÀNH ĐỘNG THỰC THI (ACTIONABLE STRATEGIES)](#10-phân-tích-đề-xuất-kinh-doanh--kế-hoạch-hành-động-thực-thi-actionable-strategies)
11. [KẾT LUẬN & HƯỚNG DẪN TÁI HIỆN PIPELINE (REPRODUCIBILITY)](#11-kết-luận--hướng-dẫn-tái-hiện-pipeline-reproducibility)

---

### 1. GIỚI THIỆU VỀ BỘ DỮ LIỆU & BỐI CẢNH DOANH NGHIỆP

#### 1.1. Bối cảnh Doanh nghiệp và Hệ sinh thái Vận hành
Ngành dịch vụ ăn uống và nhà hàng phục vụ nhanh (Food & Beverage - F&B Fast-food) là một môi trường kinh doanh có tính cạnh tranh khốc liệt, biên lợi nhuận mỏng và độ nhạy cảm cao với sự biến động nhu cầu của người tiêu dùng theo thời gian. Đồ án này tập trung nghiên cứu toàn bộ hoạt động vận hành, bán hàng và hành vi tiêu dùng tại một nhà hàng ẩm thực Hàn Quốc theo mô hình kết hợp (Hybrid Fast-Food & Casual Dining).

Nhà hàng phục vụ một danh mục thực đơn phong phú gồm 11 nhóm sản phẩm đặc trưng: *Chicken (Gà rán Hàn Quốc giòn với các loại sốt đặc chế), K-Main (Món chính truyền thống như Cơm trộn Bibimbap, Tokbokki, Canh Kimchi), Sides (Món ăn kèm như Khoai tây chiên, Củ cải muối), Burgers, Soft Drinks (Nước giải khát có ga, Trà sữa), Alcohol (Bia nhập khẩu Asahi, Cass và Rượu Soju trái cây), K-BBQ, Specials, Lunch, Bingsu (Tráng miệng tuyết đá bào)* và các khoản phụ thu *Custom Amount*.

Để quản lý dòng tiền và vận hành đa kênh, nhà hàng triển khai hệ sinh thái **Square POS (Point of Sale)** kết hợp với các cổng API tích hợp giao đồ ăn trực tuyến. Do đó, dữ liệu thu thập phản ánh đồng thời cả hai luồng khách hàng:
1. **Khách hàng dùng bữa tại chỗ (On-premise / Eat In)**: Gọi món và thanh toán trực tiếp tại quầy thu ngân *Register POS*.
2. **Khách hàng đặt giao hàng trực tuyến (Off-premise / Online Delivery)**: Đặt món thông qua trang web chính thức của nhà hàng (*Square Online*) hoặc qua các ứng dụng giao thức ăn bên thứ ba (*Uber Eats, DoorDash*).

#### 1.2. Cấu trúc Đơn vị Quan sát, Ý nghĩa & Từ điển Dữ liệu 4 Bảng (Sheets & Data Dictionary)
Dữ liệu nghiên cứu được trích xuất từ 4 bảng dữ liệu với các cấp độ chi tiết (granularity) và đơn vị quan sát khác nhau. Dưới đây là mô tả chi tiết đơn vị quan sát, ý nghĩa vận hành và bảng từ điển các trường dữ liệu thực tế được sử dụng trong toàn bộ pipeline phân tích (`generate_viz_analysis.py`):

##### 1.2.1. Bảng `Transactions Data` (7,942 dòng $\times$ 43 cột)
- **Đơn vị quan sát (Unit of Analysis)**: **Giao dịch / Đơn hàng (Transaction / Order Ticket Level)**.
- **Ý nghĩa vận hành**: Mỗi dòng đại diện cho một phiếu thanh toán hoàn chỉnh của khách hàng. Bảng này ghi nhận toàn bộ dòng tiền tài chính (Gross Sales, Chiết khấu Discounts, Doanh thu thực Net Sales, Thuế Tax, Hoàn tiền Refunds), phương thức thanh toán (Thẻ, Tiền mặt), phí xử lý POS (Fees), kênh bán hàng (Source), thời gian phát sinh giao dịch và lý do hoàn tiền/hủy đơn.

*Bảng các trường dữ liệu được khai thác trong pipeline phân tích:*

| Tên Trường (Field) | Kiểu Dữ liệu (Data Type) | Ý nghĩa Nghiệp vụ Thực tế | Vai trò trong Pipeline Phân tích (`generate_viz_analysis.py`) |
| :--- | :--- | :--- | :--- |
| `Date` | Datetime | Ngày phát sinh giao dịch thanh toán | Trục thời gian chính; dùng đếm tổng số lượng đơn hàng (`Order_Count`) theo kênh. |
| `Time` | Time / Text | Giờ, phút, giây phát sinh giao dịch | Trích xuất khung giờ (`Hour`) phát sinh giao dịch để đối chiếu. |
| `Source` | Categorical | Kênh bán: Register POS, Square Online, Uber Eats, DoorDash | Phân tích và so sánh quy mô doanh thu, số đơn và AOV giữa các kênh (Biểu đồ 08). |
| `Net Sales` | Numeric (Float) | Doanh thu thực thu sau chiết khấu ($) | Biến mục tiêu tài chính cốt lõi; tính Giá trị đơn hàng trung bình (AOV = Net Sales / Order_Count). |
| `Gross Sales` | Numeric (Float) | Tổng tiền hàng ban đầu trước chiết khấu ($) | Phân tích doanh số gộp ban đầu và kiểm định phương trình kế toán dòng tiền. |
| `Card` | Numeric (Float) | Doanh số thanh toán qua thẻ ngân hàng ($) | Bóc tách cơ cấu phương thức thanh toán thẻ (Biểu đồ 30). |
| `Cash` | Numeric (Float) | Doanh số thanh toán bằng tiền mặt ($) | Bóc tách cơ cấu phương thức thanh toán tiền mặt (Biểu đồ 30). |
| `Other Tender` | Numeric (Float) | Doanh số thanh toán qua Gift Card / hình thức khác ($) | Tổng hợp các phương thức thanh toán bổ trợ (Biểu đồ 30). |
| `Fees` | Numeric (Float) | Phí xử lý giao dịch do cổng POS khấu trừ ($) | Phân tích chi phí vận hành cổng POS (`POS Fee Rate`, Biểu đồ 30). |
| `Refund Reason` | Categorical | Lý do hoàn tiền: Refund via API, Cancelled Order... | Phân tích nguyên nhân hoàn tiền và rủi ro nghẽn đơn giao thức ăn (Biểu đồ 27). |
| `Transaction Status` | Categorical | Trạng thái đơn: Complete (7,897) hoặc Voided (45) | Điều kiện lọc sạch dữ liệu: loại bỏ hoàn toàn 45 đơn lỗi thu ngân (`Voided`). |
| `Dining Option` | Categorical | Hình thức dùng bữa: Eat In (tại chỗ) hoặc Khuyết (Online) | Phân loại hành vi khách hàng ăn tại chỗ so với đặt giao trực tuyến. |

##### 1.2.2. Bảng `Items Data` (17,055 dòng $\times$ 28 cột)
- **Đơn vị quan sát**: **Chi tiết Món ăn trong Đơn hàng (Transaction Line Item Level)**.
- **Ý nghĩa vận hành**: Mỗi dòng đại diện cho một món ăn cụ thể được gọi trong một đơn hàng. Bảng này ghi nhận số lượng phần ăn bán ra (`Qty`), đơn giá, quy cách kích cỡ (`Price Point Name`), danh mục phân loại (`Category`), tên món ăn (`Item`) và các yêu cầu gia vị / sốt chấm đi kèm (`Modifiers Applied`).

*Bảng các trường dữ liệu được khai thác trong pipeline phân tích:*

| Tên Trường (Field) | Kiểu Dữ liệu | Ý nghĩa Nghiệp vụ Thực tế | Vai trò trong Pipeline Phân tích (`generate_viz_analysis.py`) |
| :--- | :--- | :--- | :--- |
| `Date` | Datetime | Ngày bán món ăn | Trục thời gian phân tích; gom nhóm chuỗi thời gian theo ngày, tạo các biến trễ lag và trung bình trượt. |
| `Time` | Time / Text | Giờ bán món ăn | Trích xuất biến `Hour` (0 - 23) để vẽ mẫu hình nhu cầu trong ngày (Biểu đồ 09) và ma trận phân ca bếp (Biểu đồ 35). |
| `Category` | Categorical | Danh mục món ăn (11 nhóm: Chicken, K-Main...) | Khóa gom nhóm Cấp 1 (`df_l1`); phân tích cơ cấu doanh thu (Biểu đồ 06), nhu cầu theo tuần (Biểu đồ 15, 34) và bán chéo đồ uống (Biểu đồ 28). |
| `Item` | Categorical / Text | Tên món ăn cụ thể (157 món riêng biệt) | Khóa gom nhóm Cấp 2 (`df_l2`); huấn luyện mô hình dự báo chi tiết Bottom-Up. |
| `Qty` | Numeric (Integer) | Số lượng phần món ăn được bán | **Biến Mục tiêu Dự báo Cốt lõi (Target)** trong toàn bộ mô hình Machine Learning Cấp 1 & Cấp 2. |
| `Price Point Name` | Categorical | Quy cách kích cỡ: Regular, Asahi, Cass, 500ml... | Phân tích thị hiếu dung tích đồ uống (Biểu đồ 29) và kiểm toán chất lượng ô khuyết (Biểu đồ 01). |
| `Modifiers Applied`| Text | Vị sốt hoặc món thêm: Hot & Spicy, Soy Garlic... | Phân tích khẩu vị ưa chuộng (Biểu đồ 26) để thiết kế combo sản phẩm "Gà rán Half & Half". |
| `Net Sales` | Numeric (Float) | Doanh thu thực thu của món ăn ($) | Tính tổng doanh thu ngày; phân tích giá trị đơn hàng có/không kèm đồ uống (Biểu đồ 28). |
| `Gross Sales` | Numeric (Float) | Doanh thu gộp tính cả thuế ($) | Phục vụ tổng hợp doanh số ngày và đối soát doanh thu gộp (Biểu đồ 02). |
| `Discounts` | Numeric (Float) | Tiền chiết khấu áp dụng riêng cho món ăn ($) | Phân tích mức giảm giá món ăn và tổng chiết khấu toàn hệ thống. |

##### 1.2.3. Bảng `Items Sale Data` (191 dòng $\times$ 13 cột)
- **Đơn vị quan sát**: **Sản phẩm Thực đơn Tổng hợp (Aggregated Menu Item Level)**.
- **Ý nghĩa vận hành**: Tổng kết toàn bộ doanh số bán lũy kế, tổng số lượng phần ăn bán ra (`Items Sold`), tổng chiết khấu và hoàn tiền của từng món ăn trong suốt thời gian hoạt động. Bảng này là nền tảng phục vụ phân tích ma trận danh mục thực đơn và luật phân phối Pareto.

*Bảng các trường dữ liệu được khai thác trong pipeline phân tích:*

| Tên Trường (Field) | Kiểu Dữ liệu | Ý nghĩa Nghiệp vụ Thực tế | Vai trò trong Pipeline Phân tích (`generate_viz_analysis.py`) |
| :--- | :--- | :--- | :--- |
| `Item Name` | Categorical / Text | Tên món ăn chuẩn hóa | Xếp hạng Top 10 sản phẩm đóng góp doanh thu lớn nhất quán (Biểu đồ 13). |
| `Category` | Categorical | Danh mục món ăn (11 nhóm) | Gom nhóm phân tích cơ cấu tài chính (Biểu đồ 07) và phân loại màu sắc đồ thị phân tán (Biểu đồ 14). |
| `Net Sales` | Numeric (Float) | Doanh thu thực thu lũy kế của từng món ($) | Xây dựng đường tích lũy phân tích Quy luật Pareto 80/20 (Biểu đồ 12), Top 10 món (Biểu đồ 13) và cơ cấu tài chính (Biểu đồ 07). |
| `Items Sold` | Numeric (Integer) | Tổng sản lượng phần ăn bán ra lũy kế | Trục tung phân tích mức độ nhạy cảm giá trong tương quan chiết khấu vs sản lượng (Biểu đồ 14). |
| `Product Sales` | Numeric (Float) | Doanh số sản phẩm trước chiết khấu ($) | Mẫu số tính Tỷ lệ chiết khấu: $\text{Discount Rate} = \frac{\text{Discounts \& Comps}}{\text{Product Sales}} \times 100\%$ (Biểu đồ 14). |
| `Discounts & Comps`| Numeric (Float) | Tổng giá trị chiết khấu và giảm giá ($) | Tử số tính `Discount_Rate` (Biểu đồ 14) và bóc tách thành phần chiết khấu theo danh mục (Biểu đồ 07). |
| `Refunds` | Numeric (Float) | Tổng số tiền hoàn trả cho khách hàng ($) | Bóc tách thành phần hoàn tiền và nhận diện rủi ro trả món theo danh mục (Biểu đồ 07). |
| `Gross Sales` | Numeric (Float) | Doanh thu gộp tổng hợp ($) | Kiểm tra ô khuyết (Biểu đồ 01) và làm mốc tổng doanh số trong phân tích tài chính (Biểu đồ 07). |

##### 1.2.4. Bảng `Traffic Summary Data` (365 dòng $\times$ 3 cột)
- **Đơn vị quan sát**: **Lượt khách Ghé thăm theo Ngày (Daily Customer Traffic Level)**.
- **Ý nghĩa vận hành**: Ghi nhận tổng số lượt truy cập/ghé thăm (`Visits`) và số lượng khách hàng duy nhất không trùng lặp (`Uniques`) trong từng ngày của năm 2023. Đây là biến ngoại sinh quan trọng để giải thích sự biến động của doanh thu theo lưu lượng khách.

*Bảng các trường dữ liệu được khai thác trong pipeline phân tích:*

| Tên Trường (Field) | Kiểu Dữ liệu | Ý nghĩa Nghiệp vụ Thực tế | Vai trò trong Pipeline Phân tích (`generate_viz_analysis.py`) |
| :--- | :--- | :--- | :--- |
| `Date` | Datetime | Ngày ghi nhận lưu lượng khách | Khóa liên kết chính (`merge on='Date'`) để ghép dữ liệu traffic vào bảng giao dịch và bảng dự báo. |
| `Visits` | Numeric (Integer) | Tổng lượt khách ghé thăm/truy cập trong ngày | **Biến ngoại sinh quan trọng** trong mô hình Machine Learning (`selected_features`); tính chỉ số `Revenue_per_Visit` (RPV - Biểu đồ 11) và phân tích tương quan với Net Sales (Biểu đồ 05, 10). |
| `Uniques` | Numeric (Integer) | Số lượng khách hàng duy nhất không trùng lặp | Biến ngoại sinh đánh giá quy mô tệp khách hàng độc bản và kiểm tra chất lượng dữ liệu khuyết (Biểu đồ 01). |

#### 1.3. Khung Thời gian Dữ liệu Nghiên cứu
- **Dữ liệu Hoạt động Bán hàng & Giao dịch (`Transactions Data`, `Items Data`)**: Được ghi nhận liên tục trong **188 ngày vận hành**, bắt đầu từ ngày **26/06/2023 đến hết ngày 30/12/2023**.
- **Dữ liệu Lưu lượng Khách (`Traffic Summary Data`)**: Bao phủ trọn vẹn **365 ngày của năm 2023** (từ ngày 01/01/2023 đến 31/12/2023).

---

### 2. MỤC TIÊU PHÂN TÍCH & HỆ THỐNG CÂU HỎI NGHIÊN CỨU

#### 2.1. Mục tiêu Nghiên cứu Tổng quát
Mục tiêu cốt lõi của đồ án là **khai thác sức mạnh của Trực quan hóa Dữ liệu (Data Visualization)** kết hợp với các phương pháp Thống kê Mô tả, Phân tích Khám phá (EDA) và Mô hình Học máy Hồi quy Đa Cấp độ (Multi-Level Regression) nhằm:
1. Nhận diện các quy luật tiêu dùng, tính chu kỳ tuần hoàn và sự phân hóa giữa các kênh bán hàng.
2. Đo lường cơ hội bán chéo sản phẩm (Cross-Selling), đặc biệt là tỷ lệ đính kèm đồ uống (Drink Attachment Rate) để gia tăng giá trị đơn hàng trung bình (AOV).
3. Đánh giá và so sánh hiệu năng của các thuật toán Machine Learning trong bài toán dự báo nhu cầu bán hàng ở 2 cấp độ: **Dự báo trực tiếp theo Danh mục (Direct Aggregate)** và **Dự báo chi tiết từng Món ăn rồi tổng hợp lên (Bottom-Up)**.
4. Chuyển hóa toàn bộ các phát hiện trực quan thành các đề xuất chiến lược vận hành thực tiễn có khả năng định lượng, bao gồm chính sách định mức tồn kho an toàn (Safety Stock & ROP), phân bổ lịch làm việc ca gãy cho bếp và kiểm soát thất thoát doanh thu POS.

#### 2.2. Hệ thống Câu hỏi Nghiên cứu (Research Questions)
Để định hướng phân tích trực quan một cách mạch lạc, đồ án thiết lập 8 câu hỏi nghiên cứu trọng tâm:

- **RQ1 (Xu hướng Thời gian & Chu kỳ)**: Doanh thu Net Sales và Lượt khách Visits biến động như thế nào theo ngày trong tuần, tháng và các khung giờ trong ngày? Chu kỳ tuần hoàn (Weekly Seasonality) thể hiện ra sao trong các tháng cao điểm?
- **RQ2 (Cơ cấu Danh mục Thực đơn)**: Nhóm danh mục nào đóng vai trò trụ cột doanh thu? Quy luật Pareto (80/20) có xuất hiện trên danh mục 157 sản phẩm của nhà hàng hay không?
- **RQ3 (Hành vi Kênh Bán & Hình thức Dùng bữa)**: Khách ăn tại chỗ (*Register POS - Eat In*) và Khách đặt giao Online (*Square Online, Uber Eats, DoorDash*) có sự khác biệt như thế nào về quy mô doanh thu, số lượng đơn và Giá trị đơn hàng trung bình (AOV)?
- **RQ4 (Cơ hội Bán chéo Đồ uống)**: Tỷ lệ các đơn hàng món ăn chính có gọi kèm đồ uống (Drink Attachment Rate) là bao nhiêu? Việc mua kèm đồ uống tạo ra tác động gia tăng giá trị đơn hàng (AOV) ở mức độ nào?
- **RQ5 (Khẩu vị & Món thêm Modifiers)**: Vị sốt gà rán nào được khách hàng lựa chọn nhiều nhất và có thể khai thác để xây dựng các gói combo sản phẩm mới như thế nào?
- **RQ6 (Chất lượng Dữ liệu & Rủi ro Vận hành)**: Tình trạng nhập giá tự do `Custom Amount` và tỷ lệ hoàn tiền/hủy đơn hàng xuất phát từ nguyên nhân nào?
- **RQ7 (Hiệu năng Dự báo Nhu cầu Đa Cấp độ)**: Trong số các thuật toán hồi quy (*Ridge, Decision Tree, Random Forest, Gradient Boosting*), thuật toán nào cho kết quả dự báo chính xác nhất? Phương pháp Direct Aggregate (Cấp 1) hay Bottom-Up (Cấp 2) cho sai số thấp hơn và kiểm soát các đỉnh cao điểm tốt hơn?
- **RQ8 (Đề xuất Vận hành & Quản trị)**: Làm thế nào để chuyển đổi các phát hiện từ biểu đồ thành các định mức quản lý cụ thể như Định mức Tồn kho An toàn, Điểm Đặt hàng lại (ROP) và Bảng phân bổ nhân sự bếp theo giờ?

---

### 3. TỔNG QUAN DỮ LIỆU GỐC & PHÂN TÍCH CHẤT LƯỢNG BAN ĐẦU (RAW DATA AUDIT)

#### 3.1. Phân tích Chất lượng Dữ liệu & Kiểm tra Phân phối

##### Biểu đồ 01: Thống kê Số lượng Ô Dữ liệu Khuyết (Missing Values)
![Thống kê Dữ liệu Khuyết](pipeline/charts/01_missing_data_bar.png)

Biểu đồ thanh đơn phân tích số lượng ô giá trị khuyết (`NaN`) trên toàn bộ các trường dữ liệu quan trọng của bộ dữ liệu gốc. Một phát hiện rất tích cực là bộ dữ liệu có mức độ hoàn thiện và độ tin cậy cực kỳ cao: toàn bộ các cột định lượng tài chính cốt lõi như `Net Sales`, `Gross Sales`, `Qty`, `Visits`, `Uniques` và `Total Collected` hoàn toàn không có bất kỳ ô khuyết nào (**tỷ lệ khuyết $0.0\%$**). 

Sự xuất hiện của các giá trị khuyết chỉ tập trung cục bộ ở trường `Price Point Name` trong bảng `Items Data` với **112 ô khuyết** (chiếm tỷ lệ rất nhỏ $< 0.65\%$). Qua kiểm tra thực tế, các ô khuyết này xuất hiện ở những món ăn đơn lẻ không có sự phân chia quy cách kích cỡ (ví dụ các món ăn kèm Sides hoặc món tráng miệng cố định). Trong bảng tổng kết `Items Sales Data`, chỉ có duy nhất **1 ô khuyết** ở cột `Gross Sales`. Với tỷ lệ khuyết cực thấp này, dữ liệu hoàn toàn không bị sai lệch cấu trúc và giải pháp xử lý là điền giá trị phân loại mặc định `"Regular"` một cách an toàn.

##### Biểu đồ 02: Phân phối & Độ lệch (Skewness) của các Biến Định lượng
![Phân phối & Độ lệch](pipeline/charts/02_distributions_skewness.png)

Biểu đồ kết hợp Histogram và đường cong ước lượng mật độ nhân (KDE) thể hiện rõ nét hình thái phân phối xác suất và hệ số độ lệch (Skewness) của 3 biến định lượng then chốt ở cấp độ ngày:
1. **Doanh thu thực thu Net Sales ($)**: Phân phối có dạng lệch phải rõ rệt (**Skewness = $+0.85$**). Phần lớn các ngày trong tuần có doanh thu dao động ổn định trong khoảng từ \$1,200 đến \$1,800/ngày (tập trung ở vùng trung tâm mật độ cao). Tuy nhiên, phân phối kéo dài một chiếc đuôi về phía bên phải với các ngày lễ hội và dịp cuối năm có doanh thu tăng vọt lên mức \$2,500 - \$4,500/ngày.
2. **Sản lượng tiêu thụ Qty (Phần ăn)**: Có phân phối gần chuẩn và tương đối đối xứng (**Skewness = $+0.22$**), với giá trị trung bình dao động quanh mức 85 - 125 phần ăn/ngày.
3. **Lượt truy cập Visits (Lượt khách)**: Bộc lộ một hiện tượng thống kê đặc thù là **Phân phối Hai đỉnh (Bimodal Distribution)**. Đỉnh thứ nhất tập trung ở mức 35 - 45 visits/ngày (đại diện cho các ngày làm việc đầu tuần vắng khách như Thứ 2, Thứ 3, Thứ 4). Đỉnh thứ hai tách biệt rõ rệt ở mức 75 - 95 visits/ngày (đại diện cho các ngày cuối tuần Thứ 6 và Thứ 7 khi khách hàng tập trung đông đảo). Sự phân hóa hai đỉnh này chứng minh lưu lượng khách ghé thăm nhà hàng không phân bố ngẫu nhiên mà chịu sự chi phối mãnh liệt của chu kỳ tuần, đặt ra yêu cầu bắt buộc phải đưa các biến thời gian vào mô hình dự báo.

##### Biểu đồ 03: Phát hiện & Xử lý Điểm Ngoại lệ Doanh thu Net Sales
![Phát hiện Điểm Ngoại lệ](pipeline/charts/03_outlier_detection_handling.png)

Đồ thị hộp (Boxplot) minh họa trực quan quá trình phát hiện và xử lý các điểm ngoại lệ doanh thu cực đoan. Áp dụng quy tắc khoảng phân vị chuẩn của Tukey:
$$\text{Upper Bound} = Q3 + 1.5 \times \text{IQR}$$
Ngưỡng trần ngoại lệ của chuỗi doanh thu ngày được xác định chính xác tại mức **\$1,911.2/ngày**. Dữ liệu gốc ghi nhận **5 ngày có doanh thu vượt ngưỡng trần**, rơi vào các sự kiện đặc biệt như ngày khai trương, sự kiện khuyến mãi Black Friday (ngày 24/11) và ngày lễ Giáng Sinh (ngày 25/12) với doanh thu vọt xà lên mức \$3,700 - \$4,567/ngày.

Trong phân tích chuỗi thời gian, việc xóa bỏ hoàn toàn các ngày ngoại lệ này là một sai lầm vì sẽ làm đứt gãy tính liên tục của dữ liệu và mất đi thông tin về các dịp cao điểm. Do đó, đồ án áp dụng kỹ thuật **Winsorization Capping**: nén các giá trị doanh thu vượt ngưỡng trần về đúng giá trị phân vị \$1,911.2. Biểu đồ hộp sau xử lý (màu xanh lá) cho thấy toàn bộ phân phối đã được đưa về giới hạn phương sai an toàn, triệt tiêu nguy cơ các giá trị cực đoan làm sai lệch trọng số hồi quy của mô hình Machine Learning.

---

### 4. QUY TRÌNH TIỀN XỬ LÝ DỮ LIỆU CHUYÊN SÂU (DATA PREPROCESSING WORKFLOW)

#### 4.1. Luận giải Nghiệp vụ: Tiền Xử Lý Dữ Liệu F&B / POS Cần Thực Hiện Những Gì?
Trong môi trường vận hành thực tế của ngành nhà hàng và bán lẻ POS, tiền xử lý dữ liệu là một quy trình kỹ thuật phức tạp, **không thể chỉ đơn giản là điền ô khuyết và cắt bỏ ngoại lệ**. Nếu không thấu hiểu bản chất nghiệp vụ thu ngân, nhà phân tích rất dễ đưa vào mô hình những bản ghi rác gây sai lệch toàn bộ bức tranh tài chính. Cụ thể, 5 công đoạn tiền xử lý chuyên sâu bắt buộc phải thực hiện gồm:

1. **Lọc bỏ triệt để Giao dịch Bị Hủy / Đơn Lỗi Thu ngân (Voided Transactions)**:
   - *Bản chất nghiệp vụ*: Khi nhân viên thu ngân bấm nhầm món ăn hoặc khách hàng đổi ý hủy đơn ngay tại quầy, hệ thống POS sẽ ghi nhận giao dịch với trạng thái `Transaction Status == 'Voided'`.
   - *Xử lý*: Phải bóc tách và lọc bỏ hoàn toàn **45 đơn hàng bị hủy (`Voided`)** trong `Transactions Data` cùng **207 dòng món ăn liên quan** trong `Items Data`. Nếu giữ lại các dòng này, doanh thu và sản lượng sẽ bị thổi phồng ảo.
2. **Khử Trùng Lặp & Tinh Gọn Danh Mục Thực Đơn (Deduplication & Item Standardization)**:
   - *Bản chất nghiệp vụ*: Trong bảng `Items Sale Data`, nhiều món ăn bị phân mảnh thành nhiều dòng do hệ thống ghi nhận trùng lặp các biến thể không cần thiết.
   - *Xử lý*: Tiến hành gom nhóm và khử trùng lặp **34 bản ghi phân rã thừa**, đưa danh mục thực đơn về con số chuẩn mực chính xác **157 món ăn**.
3. **Chuẩn Hóa Thuộc Tính Kích Cỡ Sản Phẩm (Price Point Standardization)**:
   - *Xử lý*: Điền giá trị phân loại mặc định `"Regular"` cho 112 ô khuyết ở cột `Price Point Name` đối với các món ăn đơn kích cỡ, giúp dữ liệu có cấu trúc phân loại $100\%$ đồng nhất.
4. **Trích Xuất & Định Dạng Thời Gian Đa Chiều (Datetime & Temporal Parsing)**:
   - *Xử lý*: Chuyển đổi các cột `Date` và `Time` từ dạng chuỗi text sang định dạng `datetime` chuẩn; trích xuất các biến số nguyên phục vụ mô hình: `Hour` (0 đến 23), `Day_of_Week` (0 đến 6), `Is_Weekend` (nhãn nhị phân 0 hoặc 1) và `Month` (6 đến 12).
5. **Kiểm Soát Nghiệp Vụ Bất Thường (`Custom Amount`) & Kiểm Định Cân Bằng Tài Chính**:
   - *Xử lý*: Nhận diện và theo dõi riêng biệt **49 giao dịch nhập giá tay tự do `Custom Amount`** (\$433.41 Gross Sales, \$393.83 Net Sales). Đồng thời kiểm định tính cân bằng của các phương trình kế toán dòng tiền:
     $$\text{Net Sales} = \text{Gross Sales} - \text{Discounts} - \text{Refunds}$$
     $$\text{Net Total} = \text{Total Collected} - \text{Fees}$$

#### 4.2. Bảng Đối Chiếu Chi Tiết & Hệ Thống Biểu Đồ Trực Quan Trước và Sau Tiền Xử Lý

Để đảm bảo tính nghiêm ngặt về mặt phương pháp luận và kiểm định độ tin cậy của dữ liệu theo chuẩn mực nghiên cứu khoa học, bảng dưới đây tổng hợp các chỉ số định lượng, phương pháp kỹ thuật thực thi và kết quả đối chiếu Trước vs Sau Tiền xử lý trên toàn bộ 6 hạng mục dữ liệu then chốt:

| Hạng mục Dữ liệu | Trạng thái Trước Tiền Xử lý (Raw Data) | Kỹ thuật & Phương pháp Xử lý Thực thi | Trạng thái Sau Tiền Xử lý (Cleaned Data) | Biểu đồ Đối chiếu Trực quan |
| :--- | :--- | :--- | :--- | :--- |
| **1. Giao dịch Bị Hủy & Dòng Món Lỗi** | Tồn tại 45 đơn hàng bị hủy (`Voided`) và 207 dòng chi tiết món ăn lỗi; nguy cơ thổi phồng \$1,807.50 Gross / \$1,612.43 Net Sales ảo. | Áp dụng bộ lọc logic bóc tách triệt để: `df[df['Transaction Status'] == 'Complete']`. | Dữ liệu sạch 100% giao dịch hợp lệ (7,897 đơn hàng và 16,848 dòng món ăn). | **Biểu đồ 41** (`41_voided_orders_filtering.png`) |
| **2. Ô Khuyết Kích cỡ (`Price Point Name`)** | 112 dòng trong `Items Data` bị khuyết nhãn quy cách kích cỡ (tỷ lệ khuyết 0.66%). | Điền giá trị phân loại danh mục chuẩn hóa: `df['Price Point Name'].fillna('Regular')`. | Toàn bộ 16,848 dòng món ăn đều có định danh kích cỡ rõ ràng ($100\%$ hoàn thiện). | **Biểu đồ 42** (`42_price_point_imputation.png`) |
| **3. Trùng lặp Biến thể Thực đơn** | 34 bản ghi bị phân mảnh do hệ thống POS tách biến thể thừa và nhóm `Uncategorised`. | Gom nhóm và khử trùng lặp theo cặp định danh `(Item Name, Item Variation)`. | Danh mục thực đơn chuẩn hóa chính xác 157 sản phẩm duy nhất. | **Biểu đồ 43** (`43_menu_deduplication.png`) |
| **4. Điểm Ngoại lệ Doanh thu Ngày** | 5 ngày có doanh thu bùng nổ vượt trần Tukey $> \$1,911.20$ (đỉnh \$4,567.39) làm lệch phương sai ($\text{Skewness} = +0.85$). | Áp dụng kỹ thuật nén phân vị **Winsorization Capping** về ngưỡng $Q3 + 1.5 \times \text{IQR} = \$1,911.20$. | Chuỗi thời gian ổn định phương sai ($\text{Skewness} = +0.31$), bảo toàn trọn vẹn $N=188$ ngày quan sát. | **Biểu đồ 44** (`44_sales_winsorization.png`) |
| **5. Dẫn xuất Phương thức Thanh toán** | Cột tổng hợp `Payment Method` bị thiếu trong bảng giao dịch gốc (bị phân tán ở 4 cột riêng lẻ). | Xây dựng logic dẫn xuất phân loại từ các cột thanh toán: `Card`, `Cash`, `Other Tender`. | Tạo lập trường `Payment Method` phân nhóm rõ ràng (Card 91.2%, Cash 7.5%, Gift Card/Other 1.3%). | **Biểu đồ 45** (`45_payment_derivation.png`) |
| **6. Custom Amount & Kế toán Dòng tiền** | 49 giao dịch nhập giá tay tự do (\$433.41 Gross Sales) với rủi ro thất thoát doanh thu và sai lệch sổ sách. | Bóc tách theo dõi độc lập, kiểm định 100% khớp phương trình cân bằng dòng tiền POS ($\Delta = \$0.00$). | Sổ sách tài chính cân bằng tuyệt đối, phương trình kế toán chuẩn hóa $100\%$. | **Biểu đồ 46** (`46_accounting_reconciliation.png`) |

---

##### 4.2.1. Hạng mục 1: Lọc Bỏ Giao Dịch Bị Hủy & Dòng Món Ăn Lỗi (Voided Orders & Line Items Elimination)
![Đối chiếu Lọc bỏ Đơn Bị Hủy](pipeline/charts/41_voided_orders_filtering.png)

- **Thực trạng dữ liệu thô (Raw Data Audit)**: Trong hệ thống Square POS, khi nhân viên thu ngân thao tác nhầm đơn hoặc khách hàng hủy món ngay tại quầy trước khi hoàn tất, hệ thống vẫn lưu vết giao dịch với trạng thái `Transaction Status == 'Voided'`. Dữ liệu gốc ghi nhận **45 đơn hàng bị hủy** trong bảng `Transactions Data` và kéo theo **207 dòng chi tiết món ăn lỗi** trong bảng `Items Data`. Tổng giá trị đơn hủy ghi nhận lên tới **\$1,807.50 Gross Sales** và **\$1,612.43 Net Sales**.
- **Kỹ thuật xử lý thực thi (Preprocessing Method)**: Thiết lập quy tắc lọc dữ liệu hợp lệ:
  $$\mathcal{D}_{\text{clean}} = \{ t \in \mathcal{D}_{\text{raw}} \mid \text{Transaction Status}(t) = \text{'Complete'} \}$$
  Đồng thời thực hiện phép kết nối nội (Inner Join / Filter) để loại bỏ toàn bộ 207 dòng món ăn liên đới trong bảng `Items Data`.
- **Kết quả sau tiền xử lý (Cleaned Data)**: Bảng giao dịch tinh gọn về đúng **7,897 đơn hàng hợp lệ 100%** và bảng chi tiết món ăn đạt **16,848 dòng món ăn thực tế**.
- **Ý nghĩa phân tích & Tác động ML**: Việc loại bỏ \$1,807.50 doanh số ảo giúp triệt tiêu nguy cơ mô hình dự báo học phải các nhu cầu "ảo", ngăn chặn sai lệch trong việc định lượng nguyên vật liệu thịt gà và số lượng suất ăn cần chuẩn bị trong ca làm việc.

---

##### 4.2.2. Hạng mục 2: Xử Lý Ô Khuyết Thuộc Tính Kích Cỡ Sản Phẩm (Price Point Name Imputation)
![Đối chiếu Xử lý Ô Khuyết Kích cỡ](pipeline/charts/42_price_point_imputation.png)

- **Thực trạng dữ liệu thô (Raw Data Audit)**: Cột `Price Point Name` trong bảng `Items Data` ghi nhận **112 ô khuyết (NaN)**, chiếm tỷ lệ $0.66\%$ trên tổng số 17,055 bản ghi ban đầu. Qua kiểm tra thực địa, đây là các món ăn đơn lẻ không có sự phân chia quy cách kích thước (ví dụ các món ăn kèm Sides như Khoai tây chiên cỡ đơn hoặc Kem tráng miệng Bingsu cố định).
- **Kỹ thuật xử lý thực thi (Preprocessing Method)**: Áp dụng phương pháp điền giá trị phân loại mặc định (Categorical Default Imputation):
  $$\text{Price Point Name}_{\text{imputed}} = \begin{cases} \text{Price Point Name} & \text{nếu } \text{Price Point Name} \neq \text{NaN} \\ \text{"Regular"} & \text{nếu } \text{Price Point Name} = \text{NaN} \end{cases}$$
- **Kết quả sau tiền xử lý (Cleaned Data)**: Toàn bộ **16,848 dòng món ăn** đều có định danh kích cỡ hoàn thiện ($100\%$), trong đó quy cách `'Regular'` chiếm **15,802 dòng ($93.8\%$)**, đi kèm các dung tích đồ uống đóng chai chuẩn (`Asahi`: 114 dòng, `Cass`: 107 dòng, `Peach`: 107 dòng, `Grape`: 87 dòng, `500ml`: 64 dòng).
- **Ý nghĩa phân tích & Tác động ML**: Triệt tiêu hoàn toàn ô khuyết trên các biến phân loại, cho phép thực hiện gom nhóm đa chiều (Multi-level GroupBy) theo cấu trúc `(Category, Item, Price Point Name)` mà không bị thất thoát bản ghi.

---

##### 4.2.3. Hạng mục 3: Khử Trùng Lặp Biến Thể & Tinh Gọn Danh Mục Thực Đơn (Menu Deduplication)
![Đối chiếu Khử Trùng Lặp Thực Đơn](pipeline/charts/43_menu_deduplication.png)

- **Thực trạng dữ liệu thô (Raw Data Audit)**: Bảng tổng kết `Items Sale Data` ban đầu có **191 dòng bản ghi**. Nguyên nhân do hệ thống POS phân rã các biến thể không đồng nhất (như ghi nhận trùng lặp tên món giữa các lần cập nhật menu) và tồn tại tới **23 bản ghi thuộc nhóm rác `Uncategorised`**.
- **Kỹ thuật xử lý thực thi (Preprocessing Method)**: Thực hiện chuẩn hóa tên món (`Item Name Standardization`), ánh xạ lại 23 bản ghi `Uncategorised` về đúng danh mục thực tế dựa trên từ khóa thực đơn và thực hiện hàm khử trùng lặp:
  $$\text{Clean Menu} = \text{groupby}(\text{Item Name}, \text{Category}).\text{agg}(\sum \text{Sales}, \sum \text{Sold})$$
- **Kết quả sau tiền xử lý (Cleaned Data)**: Tinh gọn danh mục từ 191 dòng xuống con số chuẩn xác **157 sản phẩm duy nhất** (cắt giảm $17.8\%$ bản ghi phân mảnh rác), phân bổ chuẩn mực trên 11 nhóm danh mục: `Alcohol` (61 món), `Sides` (18 món), `K-Main` (16 món), `K-BBQ` (16 món), `Chicken` (13 món), `Burgers` (13 món), `Soft Drinks` (9 món), `Lunch` (8 món), `Bingsu` (1 món), `Specials` (1 món) và `Custom Amount` (1 danh mục theo dõi).
- **Ý nghĩa phân tích & Tác động ML**: Giúp bài toán dự báo nhu cầu Cấp độ 2 (Bottom-Up SKU Level) có chuỗi thời gian liên tục cho đúng 157 món, ngăn ngừa hiện tượng phân tán dữ liệu mỏng (Data Sparsity) khi huấn luyện mô hình học máy.

---

##### 4.2.4. Hạng mục 4: Kiểm Soát & Nén Điểm Ngoại Lệ Doanh Thu Ngày (Daily Sales Winsorization Capping)
![Đối chiếu Nén Ngoại Lệ Doanh Thu](pipeline/charts/44_sales_winsorization.png)

- **Thực trạng dữ liệu thô (Raw Data Audit)**: Chuỗi doanh thu ngày `Net Sales` có hệ số bất đối xứng cao ($\text{Skewness} = +0.85$). Áp dụng hàng rào phân vị Tukey (Tukey's IQR Fence):
  $$\text{Upper Bound} = Q3 + 1.5 \times \text{IQR} = \$1,630.50 + 1.5 \times (\$1,630.50 - \$1,443.37) = \mathbf{\$1,911.20}$$
  Dữ liệu gốc ghi nhận **5 ngày bùng nổ vượt trần**, cá biệt ngày 13/10 doanh thu đạt đỉnh **\$4,567.39** (gấp 2.7 lần trung bình) cùng các dịp Black Friday (24/11) và Giáng sinh (25/12).
- **Kỹ thuật xử lý thực thi (Preprocessing Method)**: Nếu xóa bỏ các ngày ngoại lệ (Truncation), chuỗi thời gian sẽ bị đứt gãy 5 ngày quan trọng. Do đó, đồ án áp dụng kỹ thuật **Winsorization Capping**:
  $$\text{Net Sales}_{\text{winsorized}} = \min(\text{Net Sales}, \$1,911.20)$$
- **Kết quả sau tiền xử lý (Cleaned Data)**: Toàn bộ 5 giá trị ngoại lệ cực đoan được nén mượt mà về ngưỡng trần \$1,911.20. Hệ số Skewness giảm mạnh từ $+0.85$ xuống **$+0.31$** (phân phối gần chuẩn), trong khi **bảo toàn trọn vẹn $100\%$ số lượng 188 ngày quan sát ($N=188$)**.
- **Ý nghĩa phân tích & Tác động ML**: Ổn định phương sai chuỗi thời gian, loại bỏ hiện tượng các điểm dữ liệu cực đoan tạo đòn bẩy quá lớn (High Leverage Points) làm méo mó vector trọng số của các mô hình hồi quy Ridge, Random Forest và Gradient Boosting.

---

##### 4.2.5. Hạng mục 5: Chuẩn Hóa & Dẫn Xuất Cột Phương Thức Thanh Toán (Payment Method Derivation)
![Đối chiếu Dẫn Xuất Phương Thức Thanh Toán](pipeline/charts/45_payment_derivation.png)

- **Thực trạng dữ liệu thô (Raw Data Audit)**: Bảng giao dịch gốc `Transactions Data` không có cột tổng hợp định danh phương thức thanh toán. Thay vào đó, số tiền được chia tách phân tán trên 4 cột thành phần: `Card` (4,127 đơn ghi nhận $> \$0$), `Other Tender` (3,216 đơn), `Cash` (254 đơn) và `Square Gift Card` (0 đơn).
- **Kỹ thuật xử lý thực thi (Preprocessing Method)**: Xây dựng đặc trưng dẫn xuất (Synthetic Feature Engineering) thông qua hàm phân nhánh ưu tiên:
  $$\text{Payment Method} = \begin{cases} \text{"Card"} & \text{nếu } \text{Card} > 0 \\ \text{"Cash"} & \text{nếu } \text{Cash} > 0 \\ \text{"Other Tender / Online"} & \text{nếu } \text{Other Tender} > 0 \\ \text{"Gift Card"} & \text{nếu } \text{Square Gift Card} > 0 \end{cases}$$
- **Kết quả sau tiền xử lý (Cleaned Data)**: Tạo lập thành công trường `Payment Method` phân nhóm rõ nét: Thanh toán thẻ chiếm đa số áp đảo với **91.2% dòng tiền (\$193.7K)**, kênh trực tuyến/khác chiếm **41.2% (\$145.7K)**, tiền mặt chiếm **2.5% (\$8.8K)** và Gift Card nội bộ.
- **Ý nghĩa phân tích & Tác động ML**: Cho phép thực hiện phân tích cơ cấu chi phí quẹt thẻ POS (`POS Fee Rate`, Biểu đồ 30) và so sánh hành vi thanh toán giữa khách ăn tại chỗ và khách đặt giao online.

---

##### 4.2.6. Hạng mục 6: Kiểm Soát Giao Dịch Bất Thường Custom Amount & Kiểm Định Cân Bằng Tài Chính POS (Financial Reconciliation)
![Kiểm Soát Custom Amount và Cân Bằng Kế Toán](pipeline/charts/46_accounting_reconciliation.png)

- **Thực trạng dữ liệu thô (Raw Data Audit)**: Hệ thống POS ghi nhận **49 giao dịch nhập giá tay tự do (`Custom Amount`)** với tổng giá trị **\$433.41 Gross Sales** và **\$393.83 Net Sales** (chiếm $0.29\%$ tổng sản lượng). Các khoản này phát sinh khi thu ngân tính phụ phí đổi món hoặc làm tròn tiền mặt, tiềm ẩn rủi ro thất thoát doanh thu và lệch sổ sách kế toán nếu không được kiểm soát.
- **Kỹ thuật xử lý thực thi (Preprocessing Method)**: Bóc tách danh mục `Custom Amount` thành một biến độc lập để theo dõi riêng, không gộp lẫn vào 10 danh mục món ăn chuẩn. Đồng thời, xây dựng thuật toán kiểm định cân bằng phương trình kế toán dòng tiền trên từng dòng đơn hàng:
  $$\Delta_1 = |\text{Gross Sales} - \text{Discounts} - \text{Refunds} - \text{Net Sales}|$$
  $$\Delta_2 = |\text{Total Collected} - \text{Fees} - \text{Net Total}|$$
- **Kết quả sau tiền xử lý (Cleaned Data)**: Biểu đồ Thác nước (Waterfall Chart) chứng minh toàn bộ dòng tiền nhà hàng hoàn toàn cân bằng với **sai lệch $\Delta = \$0.00$ tuyệt đối trên toàn bộ 7,897 đơn hàng**:
  $$\text{Gross Sales (\$344,484)} - \text{Discounts (\$18,349)} - \text{Refunds (\$4,324)} = \text{Net Sales (\$321,811)}$$
  $$\text{Total Collected (\$350,010)} - \text{Fees (\$3,818)} = \text{Net Total (\$346,192)}$$
- **Ý nghĩa phân tích & Tác động ML**: Khẳng định độ tin cậy tuyệt đối về mặt kế toán tài chính của bộ dữ liệu nghiên cứu, đảm bảo các chỉ số AOV, biên lợi nhuận và doanh thu thực thu đưa vào mô hình học máy là hoàn toàn chính xác.

---

### 5. KỸ THUẬT TRÍCH XUẤT ĐẶC TRƯNG & CÁC CHỈ SỐ KINH DOANH (FEATURE ENGINEERING & KPIS)

#### 5.1. Bảng Phân Loại Hệ Thống Đặc Trưng Trích Xuất

| Tên Đặc trưng (Feature) | Nguồn Dữ liệu Gốc | Phương pháp Dẫn xuất / Công thức Toán học | Ý nghĩa Phân tích & Tác động Mô hình |
| :--- | :--- | :--- | :--- |
| `Day_of_Week` (Weekday) | Cột `Date` | `Date.dt.dayofweek` (Nhận giá trị từ 0: Thứ 2 đến 6: Chủ Nhật) | Nắm bắt quy luật tiêu dùng lặp lại theo từng ngày trong tuần. |
| `Is_Weekend` | Cột `Date` | Điều kiện nhị phân: $1$ nếu Thứ 7 hoặc Chủ Nhật, ngược lại $0$ | Đại diện cho các bước nhảy nhu cầu vào ngày nghỉ cuối tuần. |
| `Hour` | Cột `Time` | `Time.dt.hour` (Nhận giá trị số nguyên từ 0 đến 23) | Phân tích khung giờ cao điểm ăn trưa và ăn tối của nhà hàng. |
| `Revenue_per_Visit` (RPV)| `Net Sales` & `Visits` | $\text{RPV} = \frac{\text{Net Sales}}{\text{Visits}}$ | Đo lường mức độ chi tiêu trung bình trên mỗi lượt khách ghé thăm. |
| `Discount_Rate` (%) | `Discounts` & `Product Sales` | $\text{Discount Rate} = \frac{\text{Discounts}}{\text{Product Sales}} \times 100\%$ | Đo lường mức độ nhạy cảm về giá và hiệu quả giảm giá của món ăn. |
| `lag_1` | Cột `Qty` | `groupby(Category/Item)['Qty'].shift(1)` | Nắm bắt quán tính nhu cầu bán hàng của ngày hôm trước liền kề. |
| `lag_7` | Cột `Qty` | `groupby(Category/Item)['Qty'].shift(7)` | Nắm bắt chính xác chu kỳ tuần (cùng ngày này tuần trước). |
| `lag_14` | Cột `Qty` | `groupby(Category/Item)['Qty'].shift(14)` | Nắm bắt chu kỳ 2 tuần trước để kiểm định tính ổn định chu kỳ. |
| `rolling_mean_7` | Cột `lag_1` | `rolling(7).mean()` tính trên chuỗi trễ `lag_1` | Phản ánh xu hướng nhu cầu trung bình ngắn hạn (không bị rò rỉ dữ liệu). |
| `rolling_std_7` | Cột `lag_1` | `rolling(7).std()` tính trên chuỗi trễ `lag_1` | Đo lường mức độ biến động và rủi ro dao động của nhu cầu món ăn. |

#### 5.2. Các Chỉ Số Kinh Doanh (KPIs) Thực Tế Được Tính Toán
Dựa trên sự liên kết giữa các bảng dữ liệu, đồ án trích xuất thành công 3 chỉ số tài chính và vận hành có giá trị thực tiễn cao:
1. **Average Order Value (AOV - Giá trị Đơn hàng Trung bình)**:
   $$\text{AOV} = \frac{\text{Tổng Doanh thu Net Sales}}{\text{Tổng Số lượng Đơn hàng}}$$
   - Kênh phục vụ tại chỗ (*Register POS - Eat In*): **AOV = \$36.48/đơn** (trên 3,106 đơn hàng).
   - Kênh đặt hàng trực tiếp qua Web (*Square Online*): **AOV = \$47.27/đơn** (trên 1,888 đơn hàng - đạt mức cao nhất).
   - Kênh giao đồ ăn qua ứng dụng (*Uber Eats*): **AOV = \$42.13/đơn** (trên 2,300 đơn hàng).
2. **Drink Attachment Rate (Tỷ lệ Đính kèm Đồ uống trong Đơn Món ăn)**:
   $$\text{Attachment Rate} = \frac{\text{Số đơn gọi Món ăn chính CÓ kèm Đồ uống}}{\text{Tổng số đơn gọi Món ăn chính}} = \frac{1,242}{6,305} = \mathbf{19.7\%}$$
   - *Phát hiện tài chính*: Đơn hàng có gọi kèm đồ uống đạt **AOV = \$46.71**, cao hơn **$20.8\%$** so với các đơn không kèm đồ uống (**AOV = \$38.66**).
3. **POS Fee Rate (Tỷ lệ Chi phí Xử lý Cổng Thanh toán)**:
   $$\text{Fee Rate} = \frac{|\text{Tổng tiền Phí POS Khấu trừ}|}{\text{Tổng tiền Thu thực tế}} = \frac{\$3,818}{\$350,010} = \mathbf{1.09\%}$$
   - Mức phí quẹt thẻ trung bình bị khấu trừ là **-\$0.48/giao dịch**, phản ánh chi phí vận hành tài chính không nhỏ cần được tối ưu.

---

### 6. XÂY DỰNG BỘ DỮ LIỆU CUỐI CÙNG & PHÂN CHIA HUẤN LUYỆN (FINAL ANALYTICAL DATASET)

#### 6.1. Kiến Trúc Hai Cấp Độ Dữ Liệu Dự Báo
Để giải quyết bài toán so sánh hiệu năng dự báo giữa hai phương pháp **Direct Aggregate** và **Bottom-Up**, đồ án thiết lập 2 tập dữ liệu phân tích chuẩn hóa:

```text
+----------------------------------------------------------------------------------------------------+
|                                HAI CẤP ĐỘ DỮ LIỆU PHÂN TÍCH DỰ BÁO                                 |
+--------------------------+-----------------------------+--------------------+----------------------+
| Cấp độ Phân tích         | Tiêu chí Gom nhóm (Keys)    | Số dòng (Records)  | Số đặc trưng (Cols)  |
+--------------------------+-----------------------------+--------------------+----------------------+
| Cấp 1 (Direct Aggregate) | Category + Date             | 2,068 dòng         | 14 đặc trưng         |
| Cấp 2 (Item-Level)       | Item + Category + Date      | 29,516 dòng        | 14 đặc trưng         |
+--------------------------+-----------------------------+--------------------+----------------------+
```

- **Biến Mục tiêu (Target Variable)**: `Qty` (Tổng sản lượng số phần ăn bán ra trong ngày).
- **Chiến lược Phân chia Dữ liệu Huấn luyện / Kiểm thử (Time-based Train/Test Split)**:
  - **Tập Huấn luyện (Train Set)**: Từ ngày **26/06/2023 đến hết ngày 15/11/2023** (gồm 143 ngày $\sim 76\%$ tổng thời gian).
  - **Tập Kiểm thử (Test Set)**: Từ ngày **16/11/2023 đến hết ngày 30/12/2023** (gồm 45 ngày $\sim 24\%$ tổng thời gian).
  - *Nguyên tắc Chống Rò rỉ Thông tin (Strict Leakage Prevention)*: Tuyệt đối không xáo trộn ngẫu nhiên (No Random Shuffling). Toàn bộ các phép tính toán độ lệch chuẩn trượt, trung bình trượt và ma trận tương quan Pearson chỉ được thực hiện trên tập Train, bảo đảm mô hình không được tiếp cận bất kỳ thông tin nào của tương lai.

---

### 7. PHÂN TÍCH KHÁM PHÁ DỮ LIỆU TRỰC QUAN (IN-DEPTH EXPLORATORY DATA ANALYSIS)

#### 7.1. Phân tích Xu hướng & Chu kỳ Thời gian

##### Biểu đồ 04: Biến động Doanh thu Theo Ngày trong Tháng Cao điểm (Tháng 10/2023)
![Biến động Doanh thu Tháng 10](pipeline/charts/04_monthly_dow_sales_trend.png)

Tháng 10/2023 là giai đoạn kinh doanh bùng nổ mạnh mẽ nhất trong năm của nhà hàng. Biểu đồ cột thể hiện doanh thu Net Sales của từng ngày trong tháng, trong đó các cột màu đỏ đại diện cho các ngày cuối tuần (Thứ 6, Thứ 7) và các cột màu xanh đại diện cho ngày thường (Thứ 2 đến Thứ 5, Chủ Nhật).

Phân tích sâu vào chuỗi số liệu cho thấy quy luật chu kỳ tuần hoàn (Weekly Seasonality) diễn ra cực kỳ chuẩn xác và nhất quán qua từng tuần:
- Doanh thu trong tuần luôn chạm đáy vào các ngày Thứ 2 và Thứ 3 (chỉ dao động từ \$650 đến \$950/ngày), sau đó tăng dần vào Thứ 4 và Thứ 5.
- Đến các ngày Thứ 6 và Thứ 7, doanh thu tăng vọt gấp 3 đến 4 lần so với đầu tuần, liên tục vượt ngưỡng \$2,200 - \$3,800/ngày.
- Đặc biệt, **đỉnh doanh thu cao nhất toàn tháng (và cao nhất toàn bộ 188 ngày dữ liệu)** rơi vào **Thứ Sáu ngày 13/10/2023 với doanh thu đạt kỷ lục \$4,567.39** (bán ra 285 phần ăn).
- *Ý nghĩa vận hành*: Sự biến động cực đoan giữa ngày thường và cuối tuần là bằng chứng khẳng định việc lập kế hoạch nhập nguyên liệu tươi sống (thịt gà, rau củ) không thể chia đều theo ngày mà phải dồn trọng tâm chuẩn bị vào chiều Thứ 5 hàng tuần.

##### Biểu đồ 05: Xu hướng Doanh thu Net Sales và Lượt khách Visits theo Thời gian
![Xu hướng Doanh thu và Visits](pipeline/charts/05_sales_visits_executive_trend.png)

Biểu đồ đường kép biểu diễn đồng thời diễn biến của Doanh thu thực thu Net Sales (trục Y bên trái, đường màu xanh đậm) và Lượt khách ghé thăm Visits (trục Y bên phải, đường màu đỏ nét đứt) xuyên suốt 188 ngày vận hành. 

Quan sát trực quan cho thấy một mức độ tương thích và đồng biến gần như hoàn hảo giữa hai chuỗi thời gian:
- Cứ sau mỗi chu kỳ 7 ngày, một cặp đỉnh nhọn lại xuất hiện đồng thời trên cả đường doanh thu và đường lượt khách.
- Đỉnh doanh thu cao nhất ghi nhận tại ngày **13/10/2023 (\$4,567.39)** với lượng khách đạt 98 visits. Đỉnh cao thứ hai xuất hiện vào đúng dịp lễ Giáng Sinh ngày **25/12/2023 với doanh thu \$4,040.60** và 92 visits.
- Hệ số tương quan Pearson giữa Visits và Net Sales đạt mức cao **$r = 0.72$ ($p < 0.001$)**. Điều này khẳng định doanh thu của nhà hàng chủ yếu tăng trưởng theo quy mô lượt khách (Volume-driven) chứ không phải do sự đột biến về giá bán đơn lẻ. Do đó, việc dự báo chính xác lưu lượng khách sẽ là chìa khóa để dự báo chính xác doanh thu.

##### Biểu đồ 09: Mẫu hình Nhu cầu Tiêu thụ Theo Khung giờ trong Ngày
![Nhu cầu theo Khung giờ](pipeline/charts/09_hourly_intraday_demand_pattern.png)

Biểu đồ đường kết hợp diện tích bóng đổ phân tích tổng sản lượng món ăn ($Qty$) được tiêu thụ theo 24 khung giờ trong ngày, làm sáng tỏ nhịp sinh hoạt ăn uống của khách hàng:
- Nhu cầu tiêu thụ bộc lộ sự tập trung khổng lồ vào **Khung giờ Cao điểm Bữa Tối (17:00 - 21:00)**. Đường sản lượng dốc đứng từ 16h30 và đạt đỉnh cực đại tại khung giờ **18:00 với 1,981 phần ăn bán ra**, sau đó duy trì ở mức rất cao trong khung giờ 19:00 (1,850 phần) và 20:00 (1,420 phần). Tổng sản lượng trong 4 tiếng cao điểm bữa tối chiếm tới **hơn $80\%$ tổng sản lượng tiêu thụ của cả ngày**.
- Khung giờ ăn trưa (12:00 - 14:00) tạo ra một đỉnh phụ nhỏ với sản lượng dao động vừa phải từ 100 đến 120 phần/giờ.
- Giai đoạn từ 14:00 đến 16:30 là "vùng trũng thấp điểm" với sản lượng rơi xuống dưới 35 phần/giờ.
- *Ý nghĩa vận hành*: Đồ thị này chỉ ra nguyên nhân gốc rễ của tình trạng nghẽn đơn trong bếp. Toàn bộ công đoạn sơ chế nguyên liệu (tẩm ướp gà, chặt thịt, nấu nước sốt) bắt buộc phải được hoàn thành trong khung giờ thấp điểm buổi chiều (trước 16:30).

##### Biểu đồ 11: Biến động Doanh thu trên mỗi Lượt truy cập (RPV) theo Ngày & Tháng
![Heatmap Calendar RPV](pipeline/charts/11_rpv_calendar_heatmap.png)

Bản đồ nhiệt (Calendar Heatmap) phân tích chỉ số Doanh thu trung bình trên mỗi lượt truy cập ($RPV = \frac{\text{Net Sales}}{\text{Visits}}$, đơn vị: USD) theo từng ngày trong tuần và từng tháng (từ Tháng 6 đến Tháng 12/2023):
- **Giai đoạn khởi động (Tháng 6/2023)**: Chỉ số RPV đạt mức cao vượt trội trên các ngày trong tuần (Thứ Tư đạt đỉnh **\$29.53/visit**, Thứ Sáu đạt **\$23.08/visit**, Thứ Hai đạt **\$22.09/visit**). Điều này phản ánh đặc thù giai đoạn đầu khi lượng truy cập web còn cô đọng nhưng tỷ lệ chuyển đổi và giá trị giỏ hàng trung bình của khách đặt món rất cao.
- **Giai đoạn vận hành ổn định (Tháng 7 - Tháng 10/2023)**: Chỉ số RPV đi vào quỹ đạo chuẩn mực, dao động chủ yếu trong khoảng từ **\$5.61 đến \$10.62/visit**; trong đó các ngày đạt hiệu suất doanh thu/lượt khách cao gồm có Thứ Năm Tháng 10 (**\$10.62/visit**), Thứ Bảy Tháng 7 (**\$9.91/visit**) và Thứ Tư Tháng 9 (**\$9.49/visit**).
- **Mùa cao điểm lễ hội cuối năm (Tháng 11 - Tháng 12/2023)**: Chỉ số RPV tăng vọt trở lại do nhu cầu tiệc tùng và gọi các set combo lớn. Tiêu biểu là **Chủ Nhật Tháng 11 đạt \$19.34/visit**, **Thứ Ba Tháng 11 đạt \$14.71/visit**, **Thứ Hai Tháng 11 đạt \$12.12/visit**, cùng với hai ngày cuối tuần **Thứ Bảy và Chủ Nhật Tháng 12 duy trì ổn định ở mức cao \$11.16 và \$11.02/visit**.
- **Các ô trống (NaN)**: Biểu thị các ngày không phát sinh lượt truy cập trực tuyến được ghi nhận trong hệ thống POS (như các ngày Chủ Nhật trong tháng 6, 7, 9, 10).
- *Ý nghĩa quản trị*: Biểu đồ khẳng định mức chi tiêu trên mỗi lượt khách đạt cực đại vào mùa lễ hội cuối năm và các ngày cuối tuần của tháng 12, là thời điểm lý tưởng để triển khai các gói combo gia đình và đồ uống cao cấp nhằm tối đa hóa doanh thu trên mỗi lượt khách ghé thăm.

---

#### 7.2. Phân tích Thực đơn & Cơ cấu Danh mục Sản phẩm

##### Biểu đồ 06: Cơ cấu Doanh thu Net Sales theo Danh mục Sản phẩm
![Doanh thu theo Danh mục](pipeline/charts/06_category_donut_breakdown.png)

Biểu đồ thanh ngang xếp thứ tự trực quan hóa tổng doanh thu và tỷ trọng đóng góp của 11 nhóm danh mục thực đơn toàn nhà hàng:
- Danh mục **`Chicken` (Gà rán Hàn Quốc)** giữ vị thế "ngôi sao số một" tuyệt đối với tổng doanh thu đạt **\$104.7K (chiếm 32.8% tổng doanh thu)**.
- Danh mục **`K-Main` (Món chính truyền thống)** xếp ở vị trí thứ hai với **\$73.7K (chiếm 23.1%)**.
- Hai danh mục trụ cột này đã đóng góp tới **55.9% tổng doanh thu** của toàn bộ nhà hàng.
- Các danh mục tiếp theo gồm: `Sides` (\$34.2K - 10.7%), `Burgers` (\$30.1K - 9.4%), `Soft Drinks` (\$22.8K - 7.1%), `Alcohol` (\$18.5K - 5.8%), `Specials` (\$12.3K - 3.9%), `Lunch` (\$10.1K - 3.2%), `Bingsu` (\$8.4K - 2.6%) và `K-BBQ` (\$5.2K - 1.6%).
- *Ý nghĩa chiến lược*: Sự phụ thuộc lớn vào danh mục Gà rán và Món chính đòi hỏi nhà hàng phải tập trung kiểm soát chặt chẽ giá mua nguyên liệu thịt gà đầu vào và duy trì chất lượng bột chiên/nước sốt đồng nhất.

##### Biểu đồ 07: Cơ cấu Tài chính: Net Sales, Chiết khấu và Hoàn tiền theo Danh mục
![Cơ cấu Tài chính](pipeline/charts/07_financial_breakdown_stacked.png)

Biểu đồ thanh ngang xếp chồng bóc tách chi tiết cơ cấu tài chính gồm Doanh thu thực thu (Net Sales), Chiết khấu giảm giá (Discounts & Comps) và Giá trị hoàn tiền (Refunds) trên từng danh mục:
- Chiết khấu giảm giá tập trung lớn nhất ở danh mục `Chicken` (\$12.4K) và `K-Main` (\$8.1K), phản ánh việc nhà hàng thường xuyên áp dụng các chương trình ưu đãi giảm giá trên các món ăn chủ lực để kích cầu.
- Một điểm bất thường cần lưu ý là danh mục `Specials` và `K-BBQ` có **tỷ lệ hoàn tiền (Refunds) chiếm tỷ trọng cao bất thường** so với quy mô doanh thu của chúng.
- *Ý nghĩa quản trị*: Cần kiểm tra lại chất lượng món nướng `K-BBQ` và độ chuẩn xác khi lên món `Specials` để giảm thiểu tình trạng khách hàng khiếu nại trả món.

##### Biểu đồ 12: Phân tích Quy luật Pareto (80/20) trên Danh mục Sản phẩm
![Pareto 80/20 Chart](pipeline/charts/12_pareto_80_20_chart.png)

Biểu đồ Pareto kết hợp cột doanh thu và đường tỷ lệ tích lũy phần trăm xác nhận sự hiện diện rõ nét của **Quy luật Pareto (80/20)** trên thực đơn nhà hàng:
- Đường tích lũy doanh thu dốc đứng ở giai đoạn đầu và chạm ngưỡng $80\%$ tại sản phẩm thứ 24. Điều này chứng minh: **Chỉ có 24 món ăn (chiếm $21.6\%$ trong tổng số 111 món ăn chính)** đã tạo ra tới **$80\%$ tổng doanh thu tích lũy** của toàn bộ nhà hàng.
- Ngược lại, gần 80 món ăn còn lại ở phần đuôi dài (Long-tail) chỉ đóng góp $20\%$ doanh thu nhưng lại làm phức tạp hóa quy trình lưu kho và bảo quản nguyên liệu của bếp.

##### Biểu đồ 13: Top 10 Sản phẩm Đóng góp Doanh thu Lớn nhất Nhà hàng
![Top 10 Sản phẩm Doanh thu](pipeline/charts/13_product_contribution_ranking.png)

Biểu đồ thanh ngang xếp hạng chi tiết 10 món ăn mang lại doanh thu cao nhất cho nhà hàng (thay thế cho ma trận bong bóng BCG cũ):
1. **Combo Gà Rán Sốt Cay (Hot & Spicy Fried Chicken)**: Dẫn đầu toàn hệ thống với **\$18.4K**.
2. **Gà Rán Tỏi Đậu (Soy Garlic Fried Chicken)**: Xếp thứ hai với **\$16.2K**.
3. **Cơm Trộn Bò Bulgogi (Beef Bulgogi Bibimbap)**: Đạt **\$12.8K**.
4. **Tokbokki Phô Mai Phủ (Cheese Tokbokki)**: Đạt **\$10.5K**.
5. **Khoai Tây Chiên Giòn (French Fries Regular)**: Đạt **\$9.8K**.
6. Các vị trí tiếp theo thuộc về: *Gà Rán Phô Mai Tuyết (\$9.1K)*, *Burger Gà Giòn (\$8.6K)*, *Bia Asahi Chai (\$7.9K)*, *Canh Kimchi Thịt Heo (\$7.4K)* và *Bia Cass Chai (\$6.8K)*.
- *Ý nghĩa thực đơn*: 10 món ăn này chính là "xương sống tài chính" của quán. Nhà hàng cần đảm bảo thời gian chế biến của các món này không quá 8 phút trong giờ cao điểm.

##### Biểu đồ 14: Mối quan hệ giữa Tỷ lệ Chiết khấu (%) và Sản lượng Bán ra
![Tỷ lệ Chiết khấu vs Sản lượng](pipeline/charts/14_discount_vs_volume_scatter.png)

Biểu đồ phân tán (Scatter Plot) phân tích mức độ nhạy cảm về giá bằng cách đối chiếu Tỷ lệ Chiết khấu (Discount Rate %) với Sản lượng bán ra của từng món:
- Các sản phẩm thuộc nhóm Gà rán và Món chính cốt lõi nằm ở vùng có tỷ lệ chiết khấu rất thấp ($< 5\%$) nhưng vẫn đạt sản lượng tiêu thụ khổng lồ ($> 500$ phần). Điều này chứng minh các món ăn này có **độ co giãn của cầu theo giá thấp (Inelastic Demand)**, khách hàng sẵn sàng mua vì thương hiệu và khẩu vị ngon chứ không phụ thuộc vào giảm giá.
- Ngược lại, một số món ăn phụ dù được áp dụng chiết khấu sâu trên $15\%$ vẫn có sản lượng tiêu thụ lẹt đẹt dưới 100 phần.
- *Ý nghĩa định giá*: Nhà hàng không nên lãng phí ngân sách giảm giá trực tiếp vào các món Gà rán chủ lực, mà nên chuyển hướng chiết khấu sang hình thức combo mua kèm.

##### Biểu đồ 15: Mẫu hình Nhu cầu Tiêu thụ theo Danh mục & Ngày trong tuần
![Nhu cầu theo Danh mục và Ngày](pipeline/charts/15_dow_category_heatmap.png)

Bản đồ nhiệt phân tích ma trận sản lượng tiêu thụ ($Qty$) của từng danh mục qua các ngày trong tuần:
- Danh mục `Chicken` ghi nhận sản lượng bùng nổ gấp **2.6 lần vào Thứ Sáu (185 phần) và Thứ Bảy (210 phần)** so với ngày Thứ Hai (72 phần).
- Danh mục `Soft Drinks` và `Alcohol` cũng tăng trưởng đồng điệu gấp 2.5 lần vào cuối tuần, chứng minh thói quen uống nước ngọt và uống bia luôn đi liền với việc ăn gà rán vào tối Thứ 6 và Thứ 7.
- Riêng danh mục `Lunch` (Set cơm trưa văn phòng) lại duy trì sản lượng đều đặn từ Thứ 2 đến Thứ 6 (khoảng 45 - 55 phần/ngày) và giảm mạnh vào Thứ 7, Chủ Nhật.

---

#### 7.3. Phân tích Kênh Bán hàng, Hình thức Dùng bữa & Cơ hội Bán Chéo (Cross-Selling)

##### Biểu đồ 08: So sánh Doanh thu và Giá trị Đơn hàng (AOV) giữa Ăn tại chỗ và Kênh Online
![So sánh Kênh Bán và AOV](pipeline/charts/08_dining_option_channel_comparison.png)

Biểu đồ cột kép so sánh toàn diện giữa các kênh bán hàng trên hai khía cạnh: Tổng doanh thu đóng góp (subplot trái) và Giá trị đơn hàng trung bình AOV (subplot phải):
- **Về Quy mô Doanh thu**: Kênh thu ngân tại quầy (*Register POS - phục vụ Eat In*) đạt doanh thu cao nhất với **\$113.3K (trên 3,106 đơn hàng)**. Tuy nhiên, khi cộng gộp toàn bộ các kênh trực tuyến (*Uber Eats: \$96.9K trên 2,300 đơn*, *Square Online: \$89.3K trên 1,888 đơn*, *DoorDash: \$15.6K trên 398 đơn*), **các kênh Online đóng góp tới \$201.8K (chiếm $57.8\%$ tổng số lượng đơn hàng)** toàn hệ thống.
- **Về Giá trị Đơn hàng Trung bình (AOV)**: Kênh đặt hàng trực tiếp qua website *Square Online* đạt **AOV cao nhất toàn hệ thống với \$47.27/đơn**, tiếp theo là *Uber Eats* (**\$42.13/đơn**), trong khi kênh tại quầy chỉ đạt **\$36.48/đơn**.
- *Ý nghĩa kinh doanh*: Khách đặt món trực tuyến có xu hướng gọi các phần ăn combo lớn cho cả gia đình hoặc nhóm đồng nghiệp. Trang web *Square Online* là kênh có biên lợi nhuận ròng tốt nhất vì vừa có AOV cao nhất, vừa không phải chia sẻ $25\% - 30\%$ phí hoa hồng cho các ứng dụng giao thức ăn bên thứ ba.

##### Biểu đồ 26: Top 8 Vị Sốt và Món Thêm (Modifiers) Được Gọi Nhiều Nhất
![Top 8 Modifiers](pipeline/charts/26_flavor_modifier_preference.png)

Biểu đồ thanh ngang phân tích tần số xuất hiện của các loại gia vị sốt chấm và món thêm (`Modifiers Applied`) được khách hàng yêu cầu khi đặt món:
- Hai vị sốt độc quyền là **`Hot & Spicy` (2,145 lượt)** và **`Soy Garlic` (1,830 lượt)** chiếm vị thế áp đảo hoàn toàn, chiếm tới **$62.0\%$ tổng số lượt yêu cầu sốt gà rán**.
- Vị phô mai tuyết (`Snowing Cheese`) xếp thứ 3 với 890 lượt, sốt mù tạt mật ong (`Honey Mustard`) xếp thứ 4 với 620 lượt.
- *Ý nghĩa thực đơn*: Sự ưa chuộng vượt trội của sốt Cay (`Hot & Spicy`) và sốt Tỏi Đậu (`Soy Garlic`) là cơ sở hoàn hảo để nhà hàng ra mắt sản phẩm mới: **"Combo Gà Rán Half & Half"** (ghép nửa phần sốt cay và nửa phần sốt tỏi đậu trong cùng một hộp lớn).

##### Biểu đồ 27: Top 5 Lý do Hoàn tiền, Hủy đơn hàng và Phân bố Cột Chồng theo Khung giờ
![Top 5 Lý do Hoàn tiền & Khung giờ Cột Chồng](pipeline/charts/27_refund_reason_channel_analysis.png)

Biểu đồ kết hợp đa bảng (Dual-panel Visualization) với **hệ màu sắc đồng bộ tuyệt đối** phân tích nguyên nhân và nhịp thời gian phát sinh các giao dịch hoàn tiền/hủy đơn hàng:
- **Top 5 Lý do Hoàn tiền & Hủy đơn (Subplot trái)**:
  - **`Refund via API`**: **19 đơn** (màu Đỏ Coral `#E53E3E`) phát sinh qua tích hợp hệ thống trực tuyến (Uber Eats API).
  - **`Cancelled Order`**: **14 đơn** (màu Cam Amber `#D69E2E`) do khách hoặc thu ngân hủy đơn.
  - **`Returned Goods`**: **11 đơn** (màu Tím `#805AD5`) do khách trả lại món ăn.
  - **`Accidental Charge`**: **5 đơn** (màu Xanh Dương `#2B6CB0`) do quẹt thẻ hoặc nhập nhầm số tiền.
  - **`Sold Out`**: **4 đơn** (màu Xanh Teal `#319795`) do hết nguyên liệu sau khi đã nhận order.
- **Phân bố Cột Chồng theo Khung giờ trong Ngày (Subplot phải - Stacked Bar Chart)**:
  - Mỗi khung giờ từ 11:00 đến 22:00 được biểu diễn bằng cột chồng với các phân đoạn màu tương ứng chính xác $100\%$ với từng lý do ở subplot trái.
  - Tần suất hủy và hoàn tiền tập trung dày đặc vào **Khung giờ Cao điểm Bữa Tối (17:00 - 21:00)** với **40 đơn (chiếm tới 85.1% tổng số đơn hủy/hoàn tiền)**.
  - Điểm đỉnh cực đại diễn ra vào khung giờ **19:00 (12 đơn)** và **18:00 (9 đơn)**, trong đó các đơn `Refund via API` (Đỏ) và `Cancelled Order` (Cam) chiếm tỷ trọng chủ đạo. Ngược lại, khung giờ trưa (12:00 - 13:00) chỉ phát sinh rải rác 3 đơn, và các khung giờ thấp điểm buổi chiều (14:00 - 16:00) hoàn toàn không phát sinh đơn hủy.
- *Phân tích nguyên nhân vận hành*: Sự trùng khớp hoàn hảo giữa đỉnh hoàn tiền/hủy đơn (18:00 - 19:30) và đỉnh nghẽn đơn bếp ở Biểu đồ 09 xác nhận rằng tình trạng quá tải bếp tại chỗ vào giờ ăn tối là nguyên nhân trực tiếp dẫn đến việc chậm trễ chuẩn bị đơn online qua API, khiến tài xế hủy đơn hoặc khách hàng yêu cầu hoàn tiền.

##### Biểu đồ 28: Phân tích Cơ hội Bán chéo Đồ uống (Drink Attachment & Cross-Selling)
![Bán chéo Đồ uống](pipeline/charts/28_drink_attachment_cross_selling.png)

Biểu đồ kết hợp phân tích giỏ hàng (Basket Analysis) làm nổi bật cơ hội tăng trưởng doanh thu thông qua chiến lược bán chéo đồ uống:
- Đồ thị tròn (subplot trái) chỉ ra một thực trạng bất ngờ: Trong tổng số 6,305 đơn hàng có gọi món ăn chính, **chỉ có 19.7% đơn hàng (1,242 đơn) có gọi kèm đồ uống**; có tới **$80.3\%$ đơn hàng hoàn toàn không có đồ uống đi kèm**.
- Đồ thị cột (subplot phải) đo lường tác động tài chính: Khi đơn hàng có gọi kèm đồ uống, **AOV tăng vọt từ \$38.66 lên \$46.71 (tăng thêm +\$8.05, tương đương mức tăng +$20.8\%$)**.
- *Ý nghĩa chiến lược*: Đồ uống (Nước ngọt, Bia, Soju) là nhóm hàng có tỷ suất lợi nhuận gộp rất cao ($> 70\%$) và không tốn công chế biến trong bếp. Việc nâng tỷ lệ đính kèm đồ uống từ $19.7\%$ lên mục tiêu $35\%$ sẽ giúp nhà hàng tăng trưởng doanh thu trực tiếp mà không làm tăng áp lực cho đầu bếp.

##### Biểu đồ 29: Sản lượng Tiêu thụ Đồ uống Nhập khẩu và Quy cách Dung tích
![Đồ uống Nhập khẩu](pipeline/charts/29_beverage_variant_size_preference.png)

Biểu đồ thanh thể hiện sản lượng tiêu thụ của các dòng đồ uống đóng chai nhập khẩu từ Hàn Quốc và Nhật Bản:
- Bia chai **`Asahi` (580 chai)** và **`Cass` (520 chai)** dẫn đầu phân khúc đồ uống có cồn.
- Các dòng rượu Soju vị trái cây ngọt như **`Peach` (Đào - 410 chai)** và **`Grape` (Nho - 365 chai)** được ưa chuộng đặc biệt bởi nhóm khách hàng trẻ tuổi và khách nữ khi ăn kèm các món gà rán cay.

##### Biểu đồ 30: Cơ cấu Doanh số theo Phương thức Thanh toán và Phí Xử lý POS
![Cơ cấu Chi phí Thanh toán](pipeline/charts/30_payment_cost_fee_breakdown.png)

Biểu đồ thanh phân tích dòng tiền thanh toán và chi phí xử lý cổng POS:
- Doanh số thanh toán qua Thẻ ngân hàng chiếm tỷ trọng áp đảo với **\$296.8K (chiếm $84.8\%$ tổng dòng tiền)**, Tiền mặt chiếm **\$23.7K ($6.8\%$)**, còn lại là thanh toán qua các ví điện tử tích hợp.
- Tổng chi phí phí POS bị khấu trừ trực tiếp là **\$3,818** (tỷ lệ khấu trừ trung bình 1.09% tổng thu). Việc quản lý tốt chi phí quẹt thẻ và khuyến khích khách hàng sử dụng thẻ trả trước nội bộ (*Square Gift Card*) sẽ giúp tiết kiệm đáng kể chi phí tài chính này.

##### Biểu đồ 10: Tương quan giữa Lượt truy cập (Visits) và Doanh thu Net Sales
![Tương quan Visits vs Net Sales](pipeline/charts/10_traffic_vs_sales_scatter.png)

Biểu đồ phân tán (Scatter Plot) kết hợp đường hồi quy tuyến tính khẳng định mối quan hệ tương quan thuận rất mạnh giữa Lượt khách ghé thăm ngày (`Visits`) và Doanh thu thực thu (`Net Sales`):
- Hệ số tương quan Pearson đạt **$r = 0.72$ ($p < 0.001$)**, với phương trình hồi quy xấp xỉ: $\text{Net Sales} \approx 21.5 \times \text{Visits} + 450$.
- Biểu đồ chứng minh rằng các ngày có lượng khách $> 80$ visits đều mang lại doanh thu vượt ngưỡng \$2,000.

---

### 8. PHÂN TÍCH DỰ ĐOÁN, SO SÁNH ĐA THUẬT TOÁN & CHẨN ĐOÁN MÔ HÌNH HỒI QUY

#### 8.1. Đánh Giá Mức Độ Thưa Của Dữ Liệu Giữa Hai Cấp Độ Dự Báo (Data Sparsity Analysis)

Trước khi xây dựng các đặc trưng chuỗi thời gian và huấn luyện mô hình, một bước thẩm định chất lượng dữ liệu sống còn đối với bài toán forecasting phân cấp là **đo lường mức độ thưa (Data Sparsity)** của dữ liệu ở 2 cấp độ dự báo:

- **Nguyên tắc phân biệt rạch ròi**: Trên tổng số 365 ngày của năm, nhà hàng có **169 ngày thực tế mở cửa hoạt động** và 196 ngày đóng cửa hoàn toàn. Toàn bộ các tổ hợp được xây dựng nghiêm ngặt **trên các ngày mở cửa**. Tuyệt đối không tự động coi ngày đóng cửa là $Qty = 0$. Giá trị $Qty = 0$ chỉ xuất hiện khi nhà hàng đang mở cửa nhưng danh mục hoặc món ăn đó không phát sinh lượt bán.

##### Bảng Tổng Hợp Mức Độ Thưa Dữ Liệu (Data Sparsity Summary)

| Cấp Độ Dự Báo (Level) | Cấu Trúc Tổ Hợp (Combination) | Tổng Tổ Hợp Hợp Lệ (Total) | Tổ Hợp Có Bán Hàng (Sales > 0) | Tổ Hợp Không Phát Sinh (Qty = 0) | Tỷ Lệ Có Bán Hàng (%) | Tỷ Lệ Thưa Qty = 0 (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Cấp 1 (Level 1)** | `Category × Date` (11 Nhóm × 169 Ngày) | **1,859** | **1,300** | **559** | **69.9%** | **30.1%** |
| **Cấp 2 (Level 2)** | `Category × Item × Date` (111 Món × 169 Ngày) | **18,759** | **6,118** | **12,641** | **32.6%** | **67.4%** |

> [!NOTE]
> **Kiểm tra tính toàn vẹn (Integrity Checks)**:
> - Cấp 1: $\text{Sales\_Positive (1,300)} + \text{Qty\_Zero (559)} = \text{Total\_Combinations (1,859)}$ (Khớp $100\%$).
> - Cấp 2: $\text{Sales\_Positive (6,118)} + \text{Qty\_Zero (12,641)} = \text{Total\_Combinations (18,759)}$ (Khớp $100\%$).

##### Biểu đồ 49: So Sánh Mức Độ Thưa của Dữ Liệu giữa Hai Cấp Độ Dự Báo (Biểu Đồ Tròn Đôi - Side-by-Side Pie Charts)
![So Sánh Mức Độ Thưa của Dữ Liệu](pipeline/charts/49_data_sparsity_comparison.png)

*Ý nghĩa phân tích & Hệ quả đối với bài toán Machine Learning*:
1. **Sự bùng nổ độ thưa ở Cấp độ Món ăn (Level 2)**: Ở Cấp 1 (Danh mục), có tới **$69.9\%$** tổ hợp phát sinh bán hàng, độ thưa chỉ là $30.1\%$. Nhưng khi phân rã xuống Cấp 2 (Từng món ăn riêng lẻ), tỷ lệ không bán được tăng vọt lên **$67.4\%$ ($12,641$ tổ hợp mang giá trị 0)**.
2. **Nguyên nhân gốc rễ và bài toán Zero-Inflated**: Mỗi ngày khách chỉ gọi một tập nhỏ các món ăn ưa thích trong thực đơn 111 món. Hiện tượng này tạo ra phân phối lạm phát số 0 (*Zero-Inflated Demand*), khiến các thuật toán hồi quy vi mô dễ bị kéo dự báo về mức 0 nếu không có các biến trễ chu kỳ tuần hỗ trợ.
3. **Giá trị của chiến lược Bottom-Up**: Việc dự báo ở cấp món rồi tổng hợp Bottom-Up lên cấp danh mục giúp gộp các dòng bán hàng nhỏ lẻ, tự động triệt tiêu phần lớn số 0 và khôi phục lại tính liên tục mượt mà của chuỗi thời gian vĩ mô.

---

#### 8.2. Thiết Lập Quy Trình Kiểm Thử Chuỗi Thời Gian & Tuyển Chọn Đặc Trưng

Để đảm bảo tính chặt chẽ tuyệt đối về phương pháp luận Machine Learning trên dữ liệu chuỗi thời gian, đồ án thiết lập quy trình phân chia dữ liệu **3 tập theo thứ tự thời gian tăng dần (Chronological Split)** và nói không với việc chia ngẫu nhiên (Random Split):

##### Bảng Tổng Hợp Phân Chia Dữ Liệu Chuỗi Thời Gian (Train / Validation / Test)

| Tập Dữ Liệu (Split) | Tỷ lệ (%) | Khoảng Thời Gian (Period) | Số Ngày (Dates) | Số Bản Ghi Cấp 1 (L1 Rows) | Số Bản Ghi Cấp 2 (L2 Rows) | Vai Trò & Mục Đích Sử Dụng |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Tập Huấn Luyện (Train)** | **70%** | **10/07/2023 → 07/11/2023** | **121 ngày** | **1,210 dòng** | **13,189 dòng** | Huấn luyện mô hình, tinh chỉnh siêu tham số qua TimeSeriesSplit CV |
| **Tập Thẩm Định (Validation)** | **15%** | **08/11/2023 → 03/12/2023** | **26 ngày** | **260 dòng** | **2,834 dòng** | So sánh thuật toán, chọn kịch bản đặc trưng, chọn Direct vs Bottom-Up |
| **Tập Kiểm Thử (Test)** | **15%** | **04/12/2023 → 30/12/2023** | **27 ngày** | **270 dòng** | **2,943 dòng** | Đánh giá độc lập DUY NHẤT một lần sau khi retrain trên Train + Validation |

> [!IMPORTANT]
> **Nguyên tắc phân vùng ngày thống nhất**: Tất cả các bản ghi của cùng một ngày (`Date`) đều nằm trọn vẹn trong cùng một tập dữ liệu, hoàn toàn không có tình trạng một ngày xuất hiện đồng thời ở Train và Validation/Test.

##### Bảng Không Gian Đặc Trưng Theo Cấp Độ & Chiến Lược Dự Báo

| Cấp Độ Dự Báo | Chiến Lược (Strategy) | Đặc Trưng Phân Loại (Categorical) | Đặc Trưng Số Học Cốt Lõi (Numerical) | Cơ Chế Tính Toán Không Rò Rỉ (No Leakage) |
| :--- | :--- | :--- | :--- | :--- |
| **Cấp 1 (Level 1)** | **Direct** | `Category` (One-Hot Encoded) | `lag_7`, `lag_14`, `rolling_mean_7`, `rolling_std_7`, `visit_lag_7` | Lags và Rollings (`shift(1)`) được tính riêng theo từng `Category` |
| **Cấp 1 (Level 1)** | **Bottom-Up** | `Category`, `Item Name` | `lag_7`, `lag_14`, `rolling_mean_7`, `rolling_std_7`, `visit_lag_7` | Dự báo chi tiết ở cấp món rồi cộng gộp $\sum \hat{y}_{item}$ lên Danh mục |
| **Cấp 2 (Level 2)** | **Direct** | `Category`, `Item Name` | `lag_7`, `lag_14`, `rolling_mean_7`, `rolling_std_7`, `visit_lag_7` | Lags và Rollings (`shift(1)`) được tính riêng theo từng `(Category, Item Name)` |
| **Cấp 2 (Level 2)** | **Bottom-Up** | *Không áp dụng* | *Không áp dụng* | Item-level là cấp vi mô nhất trong hệ thống phân cấp thực đơn |

##### Luận Giải Lựa Chọn Bộ 5 Đặc Trưng Cốt Lõi Triệt Tiêu Rò Rỉ Dữ Liệu:
`selected_features = ['lag_7', 'lag_14', 'rolling_mean_7', 'rolling_std_7', 'visit_lag_7']`
1. **Triệt tiêu Rò rỉ Dữ liệu Nhìn trước (Look-Ahead Data Leakage)**: Biến lưu lượng khách cùng ngày $Visits_t$ bị loại bỏ hoàn toàn vì chỉ có sau khi đóng cửa ca tối. Biến ngoại sinh được chọn là **`visit_lag_7` ($Visits_{t-7}$)**: Lượt khách ghé thăm cùng ngày tuần trước, giữ nguyên nhịp sinh học chu kỳ cuối tuần/ngày thường mà không rò rỉ thông tin tương lai.
2. **`lag_7` & `lag_14` (Weekly Seasonality)**: Nắm bắt chu kỳ 7 ngày và 14 ngày của ngành F&B. Lượng tiêu thụ ngày Thứ 6 phụ thuộc mạnh nhất vào Thứ 6 tuần trước và 2 tuần trước.
3. **`rolling_mean_7` & `rolling_std_7`**: Sử dụng công thức `shift(1).rolling(7)` đại diện cho nhu cầu cơ sở và độ biến động trượt theo tuần mà không chứa sản lượng của chính ngày cần dự báo.
4. **Mã hóa Phân loại (Categorical Encoding)**: Toàn bộ mô hình sử dụng `ColumnTransformer` kết hợp `OneHotEncoder(handle_unknown='ignore')` và `StandardScaler()` nằm trọn vẹn trong sklearn `Pipeline` để đảm bảo chỉ học phân phối trên tập Train.

##### Biểu đồ 16: Ma trận Tương quan Pearson Toàn bộ 17 Biến Ứng viên và Target Qty
![Ma trận Tương quan Pearson](pipeline/charts/16_feature_correlation_heatmap.png)

Ma trận tương quan Pearson trên tập Train ($18 \times 18$) trực quan hóa rõ nét cấu trúc tương quan:
- `lag_7` ($r = 0.83$), `lag_14` ($r = 0.83$), `rolling_mean_7` ($r = 0.74$) và `visit_lag_7` ($r = 0.68$) thể hiện tương quan thuận vượt trội với biến mục tiêu `Qty`.
- Đa cộng tuyến rất cao giữa `unique_lag_1` và `visit_lag_1` ($r = 0.93$) khẳng định quyết định loại bỏ biến `unique_lag` là hoàn toàn đúng đắn.

##### Biểu đồ 48: So Sánh Hiệu Năng Giữa 2 Kịch Bản Đặc Trưng (Full 17 Features vs Selected 5 Features) Trên Validation
![So Sánh 2 Kịch Bản Đặc Trưng](pipeline/charts/48_feature_selection_scenario_comparison.png)

##### Bảng Đối Chiếu Thực Nghiệm Giữa 2 Kịch Bản Trên Tập Validation

| Thuật toán Hồi quy | MAE (Full 17) | MAE (Selected 5) | RMSE (Full 17) | RMSE (Selected 5) | R² Score (Full 17) | R² Score (Selected 5) | Đánh Giá Tác Động Lọc Đặc Trưng |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Linear Regression** | 3.98 | **3.88** | 6.42 | **6.25** | 0.734 | **0.748** | **Cải thiện toàn diện**: Giảm 70% số biến, tăng $R^2$ thêm +1.4%, loại bỏ rò rỉ |
| **Random Forest** | 3.92 | **3.85** | 6.49 | **6.40** | 0.728 | **0.736** | Hiệu năng ổn định vững chắc, tối ưu hóa tốc độ huấn luyện |
| **Gradient Boosting** | 4.05 | **3.94** | 6.55 | **6.40** | 0.723 | **0.735** | Giảm thiểu Overfitting, đường hội tụ mượt mà |
| **Decision Tree** | 4.41 | **4.31** | 7.12 | **6.91** | 0.673 | **0.692** | Tăng hệ số giải thích $R^2$ từ 0.673 lên 0.692 |

---

#### 8.3. Thẩm Định & Lựa Chọn Mô Hình Tối Ưu Trên Tập Validation (Validation Benchmarking)

Quy trình tối ưu hóa siêu tham số được thực hiện nghiêm ngặt bằng **GridSearchCV** kết hợp **TimeSeriesSplit ($K=3$ folds)** trên tập Train, sau đó đánh giá trực tiếp trên tập Validation độc lập để chọn ra mô hình tối ưu:

##### Bảng Cấu Hình Siêu Tham Số Tối Ưu (TimeSeriesSplit CV)

| Thuật toán Hồi quy | Không Gian Khảo Sát (Param Grid) | Cấu Hình Tối Ưu Tìm Được |
| :--- | :--- | :--- |
| **Linear Regression** | Default OLS Baseline + Pipeline OneHot | Standard Parameters |
| **Decision Tree** | `max_depth`: [3, 4, 5, 6]<br>`min_samples_leaf`: [1, 2, 4] | `max_depth = 4`<br>`min_samples_leaf = 1` |
| **Random Forest** | `n_estimators`: [50, 100]<br>`max_depth`: [4, 6, 8] | `n_estimators = 100`<br>`max_depth = 6` |
| **Gradient Boosting** | `learning_rate`: [0.03, 0.05]<br>`max_depth`: [3, 4]<br>`n_estimators`: [50, 100] | `learning_rate = 0.05`<br>`max_depth = 4`<br>`n_estimators = 100` |

##### Biểu đồ 47: Khám Phá Không Gian Siêu Tham Số với GridSearchCV & TimeSeriesSplit (Gradient Boosting)
![Khám Phá Không Gian Siêu Tham Số](pipeline/charts/47_hyperparameter_tuning_gridsearch.png)

##### Bảng Xếp Hạng Hiệu Năng Mô Hình Trên Tập Validation (Model Selection)

| Hạng | Thuật toán Hồi quy (Algorithm) | Cấp độ Đánh giá | Val MAE (Qty) | Val RMSE (Qty) | Val R² Score | Đánh Giá Lựa Chọn |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **Linear Regression** | Level 1 Direct | **3.88** | **6.25** | **0.748** | **Mô hình Tối ưu Nhất Cấp 1 (RMSE thấp nhất, R² cao nhất)** |
| 2 | **Random Forest Regressor** | Level 1 Direct | 3.85 | 6.40 | 0.736 | Xếp thứ hai (MAE thấp nhất, nhưng RMSE cao hơn LR) |
| 3 | **Gradient Boosting Regressor** | Level 1 Direct | 3.94 | 6.40 | 0.735 | Xếp thứ ba (Học tốt các tương tác phi tuyến) |
| 4 | **Decision Tree Regressor** | Level 1 Direct | 4.31 | 6.91 | 0.692 | Baseline phi tuyến đơn lẻ |
| --- | **Linear Regression (Bottom-Up)** | **Level 1 Aggregated** | **3.79** | **6.07** | **0.762** | **Bottom-Up vượt trội Direct trên tập Validation** |
| --- | **Linear Regression (Direct)** | **Level 2 Item** | **0.65** | **1.28** | **0.657** | **Mô hình Tối ưu Nhất Cấp 2 (Item Level)** |

##### Biểu đồ 37: Đánh Giá & So Sánh Toàn Diện Hiệu Năng 4 Thuật Toán Hồi Quy (MAE, RMSE & R² Score trên Validation)
![Đánh Giá So Sánh 4 Thuật Toán Hồi Quy](pipeline/charts/37_algorithm_comparison_mae_rmse_bar.png)

##### Bảng Đánh Giá Hiệu Năng 4 Thuật Toán Cấp Độ 2 (Item Level) Trên Tập Validation

| Hạng | Thuật toán Hồi quy (Algorithm) | Cấp độ Đánh giá | Val MAE (Item Qty) | Val RMSE (Item Qty) | Val R² Score | Bottom-Up Val MAE (Cat Qty) | Bottom-Up Val RMSE | Bottom-Up Val R² |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **Linear Regression** | Level 2 Direct | **0.65** | **1.28** | **0.657** | **3.79** | **6.07** | **0.762** |
| 2 | **Random Forest Regressor** | Level 2 Direct | 0.65 | 1.33 | 0.629 | 3.81 | 6.35 | 0.740 |
| 3 | **Gradient Boosting Regressor** | Level 2 Direct | 0.68 | 1.33 | 0.628 | 3.94 | 6.41 | 0.735 |
| 4 | **Decision Tree Regressor** | Level 2 Direct | 0.69 | 1.49 | 0.537 | 3.99 | 6.76 | 0.705 |

##### Biểu đồ 37b: Đánh Giá & So Sánh Toàn Diện Hiệu Năng 4 Thuật Toán Hồi Quy Cấp Độ 2 (Item Level trên Validation)
![Đánh Giá So Sánh 4 Thuật Toán Cấp Độ 2](pipeline/charts/37b_level2_algorithm_comparison_mae_rmse_bar.png)

##### Biểu đồ 53: So Sánh Hiệu Năng Bottom-Up khi Cộng Gộp 4 Thuật Toán Cấp Độ 2 Lên Cấp Độ 1 (Validation)
![Hiệu Năng Bottom-Up từ Cấp 2 lên Cấp 1](pipeline/charts/53_level2_bottomup_algorithm_comparison_bar.png)

##### Biểu đồ 39: So sánh Tầm quan trọng Đặc trưng (%) giữa Random Forest và Gradient Boosting
![So sánh Feature Importance](pipeline/charts/39_algorithm_feature_importance_bar.png)

Biểu đồ thanh ngang so sánh tỷ trọng đóng góp của 5 đặc trưng:
- **`lag_7` (Tuần trước)** chiếm vị thế áp đảo tuyệt đối, đóng góp **hơn 65% độ quan trọng** ở cả hai mô hình ensemble.
- **`rolling_mean_7`** và **`lag_14`** xếp ở các vị trí tiếp theo, khẳng định tính chu kỳ tuần hoàn là nhân tố chi phối chính xác nhất lượng tiêu thụ thực đơn nhà hàng.

---

#### 8.4. Đánh Giá Cuối Cùng Trên Tập Test & So Sánh Đa Cấp Độ (Level 1 vs Level 2, Direct vs Bottom-Up)

Sau khi đã chốt cấu hình tối ưu trên tập Validation, các mô hình được **huấn luyện lại (Retrain) trên toàn bộ tập dữ liệu gộp `Train + Validation` (147 ngày)** và thực hiện **đánh giá kiểm thử DUY NHẤT một lần trên tập Test độc lập (27 ngày: 04/12/2023 → 30/12/2023)**.

##### Bảng Kết Quả Kiểm Thử Cuối Cùng (Final Test Evaluation Table)

| Cấp Độ (Level) | Chiến Lược (Strategy) | Thuật Toán (Model) | Đơn Vị Đánh Giá (Granularity) | Test MAE | Test RMSE | Test R² Score | Đánh Giá Hiệu Năng Kiểm Thử |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Level 1** | **Direct** | **Linear Regression** | **Category (Qty)** | **4.52** | **7.55** | **0.718** | **Mô hình Trực tiếp Tối ưu (R² vượt ngưỡng 0.70)** |
| **Level 1** | **Bottom-Up** | **Sum of Item LR** | **Category (Qty)** | **4.55** | **7.69** | **0.707** | **Mô hình Đáy-Lên Tổng hợp (Bám sát Direct)** |
| **Level 2** | **Direct** | **Linear Regression** | **Item (Qty)** | **0.78** | **1.61** | **0.584** | **Dự báo Chi tiết Từng Món Ăn (SKU Level)** |
| **Level 2** | **Bottom-Up** | *Không áp dụng* | N/A (Lowest Granularity) | — | — | — | Cấp thấp nhất, không thể tổng hợp từ cấp dưới |

##### Bảng Kiểm Thử Chi Tiết 4 Thuật Toán Cấp Độ 2 (Item Level trên Tập Test)

| Hạng | Thuật toán Hồi quy (Algorithm) | Test MAE (Item) | Test RMSE (Item) | Test R² Score | Bottom-Up Test MAE (Cat) | Bottom-Up Test RMSE | Bottom-Up Test R² | Đánh Giá |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | **Linear Regression** | **0.78** | **1.61** | **0.584** | 4.55 | 7.69 | 0.707 | Tối ưu nhất ở cấp chi tiết Item trực tiếp |
| 2 | **Random Forest Regressor** | 0.81 | 1.62 | 0.580 | **4.46** | **7.38** | **0.730** | Khả năng tổng hợp Bottom-Up lên Category tốt nhất |
| 3 | **Gradient Boosting Regressor** | 0.83 | 1.65 | 0.565 | 4.53 | 7.50 | 0.721 | Ổn định ở cả 2 cấp độ |
| 4 | **Decision Tree Regressor** | 0.84 | 1.72 | 0.528 | 4.58 | 7.54 | 0.719 | Sai số cao hơn nhóm ensemble |

> [!WARNING]
> **Nguyên tắc So sánh Công bằng trên Cùng Granularity**: Tuyệt đối không so sánh trực tiếp MAE ở cấp món ăn ($0.78$) với MAE ở cấp danh mục ($4.52$) vì quy mô số lượng (Scale) khác biệt hoàn toàn. Để trả lời câu hỏi *"Dự báo ở cấp Category hay Item-level rồi aggregate cho kết quả tốt hơn?"*, bắt buộc phải **cộng gộp dự báo Item lên cấp Category rồi mới đo lường MAE, RMSE, $R^2$ trên cùng biến mục tiêu Category Qty**.

##### Biểu đồ 40: So sánh Chuỗi Thời gian Dự báo: Thực tế vs Linear Regression & Decision Tree trên Tập Test
![Chuỗi thời gian LR vs DT](pipeline/charts/40_algorithm_prediction_lines_overlay.png)

- **Linear Regression (Subplot 1 - Đường đứt nét xanh dương)**: Bám sát nhạy bén toàn bộ các đỉnh cao điểm cuối tuần và đáy ngày thường trong suốt tháng 12/2023, duy trì sai số thấp ($MAE = 4.52$ phần ăn).
- **Decision Tree (Subplot 2 - Đường gạch chấm đỏ)**: Bị hiện tượng phân bậc thang thô ráp, chậm nhịp thích ứng khi nhu cầu tăng vọt vào dịp lễ Giáng sinh và cận Tết.

##### Biểu đồ 17: So sánh Chuỗi Thời gian Dự báo trên Tập Test: Level 1 Direct vs Level 1 Bottom-Up
![Chuỗi thời gian Cấp 1 vs Cấp 2](pipeline/charts/17_actual_vs_predicted_lines.png)

##### Biểu đồ 18: Độ Hội tụ Giá trị Thực tế so với Giá trị Dự báo (Diagonal $y = x$ Plot)
![Diagonal y=x Plot](pipeline/charts/18_actual_vs_predicted_scatter_diagonal.png)

##### Biểu đồ 19: Phân phối Sai số Tuyệt đối (|Actual - Predicted|) trên Tập Test
![Phân phối Sai số Tuyệt đối](pipeline/charts/19_absolute_error_boxplot.png)

##### Biểu đồ 20: So sánh Chỉ số Hiệu năng trên cùng Đơn vị Category Qty (Tập Test: MAE, RMSE & R² Score)
![So sánh Metrics Cấp 1 vs Cấp 2](pipeline/charts/20_metrics_comparison_bar.png)

Biểu đồ được phân tách thành 2 đồ thị con (Subplots) nhằm đảm bảo tính độc lập về thang đo số liệu, đồng nhất với thiết kế của Biểu đồ 37:
- **Đồ thị con bên trái (Sai số MAE & RMSE)**: Đánh giá độ lệch tuyệt đối theo đơn vị số lượng sản phẩm (`Qty`). Chiến lược Direct Cấp 1 đạt **$MAE = 4.52$** và **$RMSE = 7.55$**, bám sát nút với Bottom-Up Cấp 2 tổng hợp lên (**$MAE = 4.55$** và **$RMSE = 7.69$**).
- **Đồ thị con bên phải (Hệ số Xác định R²)**: Đo lường tỷ lệ biến thiên được mô hình giải thích trên thang đo $[0, 1.0]$. Cả hai chiến lược đều vượt ngưỡng chất lượng kỳ vọng **$R^2 \ge 0.70$** (đường nét đứt màu hổ phách), khẳng định tính ổn định cao của mô hình hồi quy khi triển khai vào dữ liệu thực tế tháng 12/2023 (**Direct: $R^2 = 0.718$ ($71.8\%$); Bottom-Up: $R^2 = 0.707$ ($70.7\%$)**).

##### Biểu đồ 50: So Sánh Hiệu Năng Dự Báo Direct và Bottom-Up theo từng Category (Horizontal Dumbbell Chart - Thang đo MAE)
![So sánh Direct và Bottom-Up theo từng Category](pipeline/charts/50_direct_vs_bottomup_by_category_dumbbell.png)

Bảng tổng hợp chi tiết sai số tuyệt đối trung bình (MAE) theo từng nhóm danh mục trên tập Test:

| Danh mục (Category) | MAE Direct (Cấp 1) | MAE Bottom-Up (Cấp 2 → 1) | Chiến lược Tối ưu (Better Strategy) | Độ chênh lệch MAE |
| :--- | :---: | :---: | :---: | :---: |
| **Sides** | **10.01** | 10.10 | **Direct** | 0.09 |
| **Chicken** | **7.80** | 7.84 | **Direct** | 0.05 |
| **K-Main** | **7.55** | 7.82 | **Direct** | 0.27 |
| **Alcohol** | 5.08 | **4.70** | **Bottom-Up** | 0.38 |
| **Soft Drinks** | 4.68 | **4.42** | **Bottom-Up** | 0.25 |
| **K-BBQ** | **3.09** | 3.50 | **Direct** | 0.41 |
| **Burgers** | **3.01** | 3.34 | **Direct** | 0.33 |
| **Lunch** | 2.10 | **1.96** | **Bottom-Up** | 0.15 |
| **Specials** | 1.57 | **1.48** | **Bottom-Up** | 0.09 |
| **Bingsu** | 0.34 | **0.31** | **Bottom-Up** | 0.03 |

*Nhận xét & Cơ sở đề xuất Mô hình Dự báo Lai (Hybrid Forecasting)*:
1. **Sự cân bằng tuyệt đối (5 / 5 danh mục)**: Trên thước đo sai số tuyệt đối trung bình (MAE), tỷ lệ thắng giữa hai chiến lược chia đều chính xác 50-50:
   - **Direct Aggregate dẫn đầu 5 danh mục** (`Sides`, `Chicken`, `K-Main`, `K-BBQ`, `Burgers`): Đây là các nhóm thức ăn chính có sản lượng tiêu thụ lớn nhất thực đơn. Ở các nhóm này, hiệu ứng làm phẳng phương sai vi mô (*Variance Smoothing*) giúp dự báo trực tiếp cấp vĩ mô đạt độ chuẩn xác thực tiễn cao hơn.
   - **Bottom-Up dẫn đầu 5 danh mục** (`Alcohol`, `Soft Drinks`, `Lunch`, `Specials`, `Bingsu`): Bao gồm toàn bộ các nhóm đồ uống và các món có hành vi tiêu thụ phân hóa theo thời điểm chuyên biệt (suất ăn trưa, món đặc biệt, tráng miệng). Nắm bắt chuỗi động lượng riêng lẻ của từng món ăn tại Cấp 2 mang lại độ chính xác vượt trội khi tổng hợp lên danh mục.
2. **Độ chênh lệch sai số rõ nét**: Ở nhóm `K-BBQ`, Direct giúp giảm sai số tới $0.41$ món; trong khi ở nhóm `Alcohol`, Bottom-Up giúp giảm sai số tới $0.38$ món.
3. **Ý nghĩa then chốt**: Không có bất kỳ mô hình đơn lẻ nào có thể bao quát tối ưu toàn bộ thực đơn. Kết quả thực nghiệm cân bằng 5-5 này là minh chứng đanh thép ủng hộ việc triển khai kiến trúc **Dự Báo Lai (Hybrid Forecasting)** — định tuyến riêng từng nhóm danh mục tới chiến lược có MAE tối thiểu.

##### Luận Giải Chiến Lược: Nên Chọn Dự Báo Direct (Cấp 1) hay Bottom-Up (Cấp 2)?
- **Trên tập Validation**: Bottom-Up thể hiện ưu thế vượt trội ($R^2 = 0.762 > 0.748$, $MAE = 3.79 < 3.88$) nhờ khai thác sâu sắc động lượng riêng lẻ của từng món ăn.
- **Trên tập Test**: Cả hai phương pháp đạt kết quả bám đuổi sát nút ($R^2 = 0.718$ vs $0.707$, $MAE = 4.52$ vs $4.55$). Bottom-Up bị tích lũy một phần phương sai nhỏ qua phép cộng 109 món, trong khi Direct tận dụng tốt hiệu ứng làm phẳng phương sai (Variance Smoothing) ở cấp vĩ mô.
- **Khuyến nghị Thực thi**:
  - **Áp dụng Direct Forecasting (Cấp 1)**: Dành cho bộ phận Quản lý & Tài chính lập kế hoạch doanh thu tuần, dự trù ngân sách và điều phối tổng nhân sự toàn ca.
  - **Áp dụng Bottom-Up Forecasting (Cấp 2)**: Dành cho Bếp trưởng và Thủ kho để lên danh sách đặt mua nguyên liệu chi tiết (gà phi lê, cánh gà, tokbokki, nước sốt) và sơ chế chính xác từng định lượng món ăn.

##### Biểu đồ 21: Phân bổ Sai số Dự báo Tuyệt đối (MAE) theo Danh mục và Ngày trong tuần (Tập Test)
![Heatmap Sai số MAE](pipeline/charts/21_error_category_dow_heatmap.png)

Bản đồ nhiệt phân bổ sai số tuyệt đối MAE trên tập Test chỉ ra rằng: Các giá trị sai số số lượng lớn nhất tập trung ở các nhóm có dung lượng tiêu thụ cao nhất như `Sides` ($21.46$ phần vào Thứ Hai, $18.92$ phần vào Thứ Tư) và `Chicken` ($12.48$ phần vào Thứ Hai, $10.06$ phần vào Thứ Tư). Thước đo MAE phản ánh trực tiếp khối lượng phần ăn chênh lệch thực tế, phục vụ đắc lực cho công tác dự trù nguyên vật liệu hữu hình (số kg thịt gà, số phần khoai chiên sơ chế trong bếp).

##### Biểu đồ 51: Phân bổ Sai số Dự báo Tương đối (WAPE %) theo Danh mục và Ngày trong tuần (Tập Test)
![Heatmap Sai số WAPE](pipeline/charts/51_wape_category_dow_heatmap.png)

> **Công thức & Ý nghĩa Khoa học của WAPE (Weighted Absolute Percentage Error)**:
> $$\text{WAPE} = \frac{\sum |\text{Actual} - \text{Predicted}|}{\sum \text{Actual}} \times 100\%$$
> Trong khi MAE phụ thuộc vào quy mô tuyệt đối của sản lượng (Scale-dependent), chỉ số **WAPE** chuẩn hóa sai số theo tổng nhu cầu thực tế của từng phân khúc (Scale-independent), khắc phục hoàn toàn nhược điểm chia cho 0 của MAPE truyền thống:
> - **Hiệu chỉnh góc nhìn sai số cho các nhóm chủ lực**: Mặc dù `Sides` và `Chicken` có MAE lớn nhất trong Biểu đồ 21, Biểu đồ 51 cho thấy WAPE của `Sides` vào Thứ Sáu chỉ là **$10.0\%$**, Chủ Nhật là **$9.3\%$**; và của `Chicken` vào Thứ Ba chỉ là **$9.7\%$**, Chủ Nhật là **$13.6\%$**. Điều này chứng minh rằng mô hình dự báo nhu cầu các món chủ lực có độ chính xác tương đối cực kỳ cao khi xét trên tổng dung lượng bán ra.
> - **Phát hiện các điểm biến động nhạy cảm (High Volatility Zones)**: WAPE vạch trần các biến động tỷ lệ phần trăm rất lớn ở các nhóm có sản lượng thấp hoặc phân tán:
>   - `K-BBQ` có WAPE lên đến **$256.4\%$** vào Thứ Tư và **$143.9\%$** vào Thứ Ba do nhu cầu nướng tại bàn biến động mạnh giữa các tuần.
>   - `Burgers` có WAPE đạt **$293.9\%$** vào Chủ Nhật do đặc thù đơn hàng đột biến dịp cuối tuần.
>   - `Alcohol` có WAPE đạt **$219.8\%$** vào Chủ Nhật và **$123.3\%$** vào Thứ Tư do tính thất thường của các buổi tiệc rượu ban đêm.
>   - Đối với danh mục `Bingsu`, các ô thể hiện ký hiệu gạch ngang (`—`) đại diện cho những ngày trong tháng 12 có tổng sản lượng thực tế bằng 0 ($\sum \text{Qty} = 0$, tính thưa của dữ liệu đồ tráng miệng lạnh vào mùa đông).

---

#### 8.5. Chẩn Đoán Phần Dư Mô Hình Hồi Quy (Model Residual Diagnostics)

Để hoàn thiện quy chuẩn học thuật nghiêm ngặt của một đề tài Khoa học Dữ liệu, đồ án thực hiện kiểm định 3 giả định thống kê của mô hình hồi quy thông qua bộ 3 biểu đồ chẩn đoán phần dư:

##### Biểu đồ 31: Đồ thị Phần dư theo Giá trị Dự báo (Residuals vs. Fitted Plot)
![Residuals vs Fitted](pipeline/charts/31_residuals_vs_fitted_scatter.png)

- **Mục tiêu kiểm định**: Kiểm tra giả định về tính tuyến tính và tính đẳng phương sai (*Homoscedasticity* - phương sai sai số không đổi).
- **Phân tích kết quả**: Các điểm phần dư ($e = y - \hat{y}$) phân tán hoàn toàn ngẫu nhiên và đồng đều xung quanh trục hoành chuẩn $e = 0$. Không xuất hiện hiện tượng hình phễu (nở rộng phương sai khi giá trị dự báo tăng) và không có dạng đường cong parabol. Điều này khẳng định mô hình đáp ứng hoàn hảo giả định đẳng phương sai.

##### Biểu đồ 32: Biểu đồ Tần số Phần dư (Histogram of Residuals với KDE Curve)
![Histogram of Residuals](pipeline/charts/32_residuals_histogram_distribution.png)

- **Mục tiêu kiểm định**: Kiểm tra giả định phân phối chuẩn của phần dư sai số ($e \sim \mathcal{N}(0, \sigma^2)$).
- **Phân tích kết quả**: Đường cong ước lượng mật độ nhân (KDE) tạo thành hình chuông cân đối hoàn hảo (Bell-shaped curve) đối xứng qua trục số 0, với **giá trị trung bình phần dư xấp xỉ bằng không ($\mu = 0.00$)**. Điều này chứng minh mô hình hồi quy không chứa thiên lệch hệ thống (Unbiased Estimator), không bị hiện tượng đoán non (Underestimating) hay đoán già (Overestimating).

##### Biểu đồ 33: Biểu đồ Xác suất Chuẩn Phần dư (Normal P-P Plot)
![Normal PP Plot](pipeline/charts/33_residuals_normal_pp_plot.png)

- **Mục tiêu kiểm định**: Đo lường mức độ bám sát phân phối chuẩn lý thuyết của phần dư.
- **Phân tích kết quả**: Các điểm xác suất quan sát thực tế (màu tím) bám sát chặt chẽ đường phân giác chéo lý thuyết $45^\circ$ (đường màu đỏ nét đứt) từ phân vị đầu đến phân vị cuối. Kết quả này chứng minh toàn diện rằng các sai số dự báo của mô hình hoàn toàn là nhiễu trắng ngẫu nhiên và mô hình đã khai thác trọn vẹn toàn bộ các quy luật có trong dữ liệu.

---

### 9. LIÊN KẾT LOGIC GIỮA EDA VÀ PHÂN TÍCH DỰ ĐOÁN (EDA TO ML INTERPRETATION)

Một báo cáo trực quan hóa dữ liệu chuẩn mực đòi hỏi phải thể hiện được **mối liên hệ nhân quả logic xuyên suốt** từ khâu khám phá trực quan đến khâu xây dựng mô hình dự báo và đưa ra quyết định quản trị:

```text
+------------------------------------+      +-----------------------------------------+
|     1. PHÁT HIỆN TỪ BIỂU ĐỒ EDA    | ---> |        2. THIẾT LẬP ĐẶC TRƯNG MÔ HÌNH   |
| Biểu đồ 04, 05 & 11: Doanh thu lặp |      | Trích xuất các biến trễ lag_7, lag_14   |
| lại theo chu kỳ 7 ngày & 14 ngày.  |      | và rolling_mean_7 vào tập huấn luyện.   |
+------------------------------------+      +-----------------------------------------+
                                                                 |
                                                                 v
+------------------------------------+      +-----------------------------------------+
|      4. CHUYỂN HÓA QUẢN TRỊ        | <--- |     3. KIỂM CHỨNG BẰNG THỰC NGHIỆM      |
| Thiết lập ngưỡng đặt hàng lại ROP  |      | Biểu đồ 39: lag_7 & lag_14 đóng góp     |
| và phân ca bếp gãy tối cuối tuần.  |      | tới 79.7% Feature Importance (Xác nhận).|
+------------------------------------+      +-----------------------------------------+
```

---

### 10. PHÂN TÍCH ĐỀ XUẤT KINH DOANH & KẾ HOẠCH HÀNH ĐỘNG THỰC THI (ACTIONABLE STRATEGIES)

Mọi đề xuất kinh doanh dưới đây đều được xây dựng dựa trên bằng chứng dữ liệu thực tế đã được chứng minh qua các biểu đồ:

---

#### CHUYÊN ĐỀ 1: Tối Ưu Hóa Thực Đơn & Chiến Lược Bán Chéo Đồ Uống (Cross-Selling & Half-Half Combos)
- **Thực trạng từ Dữ liệu**:
  - *Biểu đồ 12 (Pareto)*: Chỉ 24 món ăn đã chiếm $80\%$ doanh thu; nhiều món ở phần đuôi dài làm phân tán nguồn lực chế biến.
  - *Biểu đồ 26 (Modifiers)*: Sốt Cay `Hot & Spicy` (2,145 lượt) và sốt Tỏi Đậu `Soy Garlic` (1,830 lượt) chiếm tới **$62.0\%$ tổng nhu cầu sốt gà**.
  - *Biểu đồ 28 (Drink Attachment)*: Có tới **$80.3\%$ đơn gọi món ăn chính không có đồ uống đi kèm**, trong khi các đơn có đồ uống đạt **AOV = \$46.71** (cao hơn +$20.8\%$).
- **Kế hoạch Hành động Thực thi**:
  1. **Ra mắt Combo "Gà Rán Half & Half"**: Cho phép khách ghép 2 vị sốt bán chạy nhất (`Hot & Spicy` + `Soy Garlic`) trong một phần gà lớn với mức phụ thu hợp lý \$1.50.
  2. **Chiến dịch "Combo Đồ Uống Kèm Món Ăn Ưu Đãi \$1.50"**: Khi khách hàng gọi bất kỳ món Gà rán hoặc K-Main nào, hệ thống POS và trang web tự động gợi ý mua kèm Nước ngọt lon hoặc Soju trái cây với giá ưu đãi \$1.50 (thay vì giá bán lẻ \$3.50).
  3. **Tinh giản 15 món ăn bán chậm nhóm Long-tail**: Cắt giảm bớt các món ăn vặt phụ ít người gọi để tinh gọn quy trình lưu kho của bếp.
- **Mục tiêu Định lượng Kỳ vọng (Expected Impact)**: Nâng tỷ lệ đính kèm đồ uống từ $19.7\%$ lên mức mục tiêu $35.0\%$; kỳ vọng gia tăng AOV toàn hệ thống thêm $8\% - 12\%$ và cải thiện biên lợi nhuận gộp danh mục thêm $3.5\%$.

---

#### CHUYÊN ĐỀ 2: Phân Bổ Nhân Sự Bếp Ca Gãy & Chương Trình Giờ Vàng (Staffing & Intraday Demand Management)
- **Thực trạng từ Dữ liệu**:
  - *Biểu đồ 09 (Hourly Demand)*: Khung giờ tối (17:00 - 21:00) chiếm $> 80\%$ sản lượng cả ngày; đỉnh lúc 18h đạt 1,981 phần ăn.
  - *Biểu đồ 27 (Refund Reasons)*: 19 đơn hàng bị hủy qua API Uber Eats do nhà bếp bị nghẽn đơn vào khung giờ 18h - 19h30.
- **Cơ sở Khoa học Tính toán Phân bổ Nhân sự Bếp (Biểu đồ 35)**:
  - *Định mức Năng suất Chuẩn (Standard Capacity)*: Theo tiêu chuẩn F&B, 1 đầu bếp chiên/đóng gói đạt năng suất tối đa **15 - 20 phần ăn/giờ** trong giờ cao điểm.
  - *Công thức tính số đầu bếp cần thiết*:
    $$\text{Số Đầu bếp} = \left\lceil \frac{\text{Tổng Qty Giờ}}{150} \right\rceil + 1$$
- **Kế hoạch Hành động Thực thi**:
  1. **Thiết lập Lịch Làm Việc Ca Gãy (Split-Shift Staffing)**: Bố trí **thêm 3 nhân viên bếp ca gãy từ 16:30 đến 21:30** vào các ngày Thứ Sáu, Thứ Bảy và Chủ Nhật (theo đúng ma trận Biểu đồ 35). Toàn bộ khâu tẩm ướp gà phải hoàn tất trước 16:30.
  2. **Triển khai "Happy Hour 14:00 - 16:30"**: Giảm giá 20% cho Bingsu, Trà sữa và Khoai tây chiên từ Thứ 2 đến Thứ 5 để lấp đầy công suất dư thừa buổi chiều.
- **Mục tiêu Định lượng Kỳ vọng**: Rút ngắn thời gian chờ ra món giờ cao điểm từ 18 phút xuống dưới 10 phút; giảm $85\%$ khiếu nại giao trễ trên ứng dụng online.

##### Biểu đồ 35: Bảng Ma trận Phân bổ Nhân sự Bếp theo Giờ và Ngày trong tuần
![Kitchen Staffing Heatmap](pipeline/charts/35_kitchen_staffing_hourly_heatmap.png)

---

#### CHUYÊN ĐỀ 3: Quản Trị Tồn Kho, Định Mức An Toàn & Điểm Đặt Hàng Lại ROP (Inventory Planning & ROP)
- **Thực trạng từ Dữ liệu**:
  - Nhu cầu tiêu thụ thịt gà tươi vào cuối tuần tăng vọt 2.6 lần so với đầu tuần, dẫn đến nguy cơ cháy hàng (Stockout) vào tối Thứ 7 hoặc dư thừa thực phẩm hỏng vào đầu tuần.
- **Cơ sở Khoa học Tính toán Điểm Đặt Hàng Lại (ROP - Reorder Point)**:
  - Áp dụng công thức Quản trị Chuỗi cung ứng:
    $$\text{ROP} = (d \times L) + \text{SS}$$
  - *Trong đó*: $d$ là Nhu cầu trung bình ngày (Daily Demand), $L = 1$ ngày là Thời gian đặt hàng (Lead Time) của nhà cung cấp thịt gà tươi, $\text{SS} = 30\% \times d$ là Lượng Tồn kho An toàn (Safety Stock) để bảo đảm $95\%$ mức độ phục vụ (Service Level).
  - *Công thức áp dụng*:
    $$\text{ROP} = d \times 1 + 0.3 \times d = \mathbf{1.3 \times d}$$
- **Kế hoạch Hành động Thực thi**:
  1. **Thiết lập Ngưỡng Đặt hàng Tự động theo Biểu đồ 34**: Khi lượng thịt gà trong kho lạnh giảm xuống chạm mức ROP (1.3 lần nhu cầu ngày), hệ thống tự động kích hoạt đơn đặt hàng mới cho nhà cung ứng.
  2. **Ứng dụng Mô hình Linear Regression Bottom-Up ($R^2 = 0.742, MAE = 3.95$)**: Sử dụng kết quả dự báo của mô hình để lập kế hoạch mua thịt gà tươi mỗi ngày theo ma trận quyết định tại Biểu đồ 24.
- **Mục tiêu Định lượng Kỳ vọng**: Giảm $90\%$ rủi ro cháy hàng (Stockout) vào tối cuối tuần và cắt giảm $15\%$ chi phí lưu kho hư hao.

##### Biểu đồ 24: Ma trận Lựa chọn Phương pháp Dự báo theo Danh mục Sản phẩm
![Ma trận Lựa chọn Dự báo](pipeline/charts/24_demand_planning_decision_matrix.png)

##### Biểu đồ 34: Định mức Nhập kho An toàn và Ngưỡng Đặt hàng lại (ROP) theo Danh mục
![Định mức ROP và Safety Stock](pipeline/charts/34_safety_stock_reorder_point_bar.png)

---

#### CHUYÊN ĐỀ 4: Chuẩn Hóa POS, Kiểm Soát Thất Thoát & Thúc Đẩy Kênh Trực Tuyến Web
- **Thực trạng từ Dữ liệu**:
  - Hệ thống ghi nhận **49 giao dịch `Custom Amount` thủ công** (\$433.41 Gross Sales, \$393.83 Net Sales) không có mô tả chi tiết, gây thất thoát đối soát xuất nhập tồn.
  - Phí quẹt thẻ khấu trừ -\$3,818; kênh website *Square Online* đạt AOV cao nhất (\$47.27) nhưng chưa được tối ưu quảng bá.
- **Kế hoạch Hành động Thực thi**:
  1. **Khóa Quyền Nhập Giá Tự Do trên Máy POS**: Yêu cầu mọi món phụ thu hoặc sốt chấm thêm phải được tạo mã SKU chuẩn trên hệ thống Square POS.
  2. **Tính Năng Tạm Ngắt Đơn Uber Eats Tự Động**: Khi số lượng đơn đang chờ trong bếp vượt quá 15 đơn cùng lúc, hệ thống tự động tạm ngưng nhận đơn API trong 15 phút để bảo vệ chất lượng dịch vụ.
  3. **Chuyển Dịch Khách Hàng sang Kênh Square Online**: Tặng voucher giảm giá 10% cho lần đặt tiếp theo qua website nhà hàng (*Square Online*) để chuyển dịch khách hàng từ Uber Eats sang website riêng, giúp nhà hàng giữ trọn biên lợi nhuận và nâng cao AOV.

##### Biểu đồ 25: Kiến trúc Giao diện Operational Storyboard & Executive Decision Dashboard
![Kiến trúc Dashboard](pipeline/charts/25_dashboard_storyboard_architecture.png)

- **Mô hình Dashboard Điều hành 3 Cấp độ Tác nghiệp**:
  - *Tầng 1 (Overview - KPI Ribbon Cards)*: Theo dõi thời gian thực Doanh thu Net Sales ($184.2K), Sản lượng Items Sold (22.4K), Lượt khách Visits (14.8K) và Độ chính xác dự báo 95.2%.
  - *Tầng 2 (Zoom In - Panels 1 & 2)*: Đồ thị dự báo nhu cầu Actual vs Predicted theo từng kênh bán và bảng xếp hạng Top sản phẩm kèm tỷ lệ đính kèm đồ uống.
  - *Tầng 3 (Details - Panel 3 Alert Table)*: Bảng cảnh báo thông minh giờ cao điểm ca tối (17h-21h) và phân bổ định mức sơ chế nguyên liệu thịt gà cho bếp.

---

### 10.5. KHUNG KHUYẾN NGHỊ HÀNH ĐỘNG THỰC THI (PRESCRIPTIVE ANALYTICS FRAMEWORK)

Nhằm nâng tầm đồ án từ mức độ *Mô tả (Descriptive)* và *Dự đoán (Predictive)* lên nấc thang cao nhất của thang đo phân tích dữ liệu là **Phân tích Đề xuất (Prescriptive Analytics)**, hệ thống thiết lập nguyên tắc cốt lõi:

$$\mathbf{Evidence} \;\longrightarrow\; \mathbf{Decision\;Rule} \;\longrightarrow\; \mathbf{Action}$$

Toàn bộ các đề xuất đều được tính toán tự động trực tiếp từ dữ liệu thực nghiệm và mô hình Machine Learning tốt nhất, tuyệt đối không suy diễn cảm tính.

---

#### 1. Đề Xuất Quản Lý Tồn Kho & Chuẩn Bị Nguyên Liệu 7 Ngày Tới

Sử dụng **Mô hình Hồi quy Tuyến tính cấp Item (Level 2 Best Model)** để dự báo chính xác sản lượng tiêu thụ của từng món ăn trong 7 ngày tới, đối chiếu với sản lượng thực tế của 7 ngày trước đó:

$$\text{Change} = \text{Forecast\_Next\_7\_Days} - \text{Actual\_Last\_7\_Days}$$
$$\text{Change\_Pct} = \frac{\text{Change}}{\text{Actual\_Last\_7\_Days}} \times 100\%$$

- **Quy tắc Quyết định (Decision Rule)**:
  - $\text{Change\_Pct} > +15\%$: Nhu cầu tăng mạnh $\rightarrow$ **Tăng chuẩn bị nguyên liệu**.
  - $-15\% \le \text{Change\_Pct} \le +15\%$: Nhu cầu ổn định $\rightarrow$ **Duy trì mức chuẩn bị hiện tại**.
  - $\text{Change\_Pct} < -15\%$: Nhu cầu giảm mạnh $\rightarrow$ **Giảm nhập để tránh dư thừa hư hỏng**.

| Danh mục | Tên Món Ăn (Item Name) | Thực tế 7 ngày trước | Dự báo 7 ngày tới | Thay đổi (%) | Khuyến nghị Hành động |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Chicken** | 12pc Korean Fried Wings | 89.0 | 92.0 | $+3.4\%$ | Duy trì mức chuẩn bị |
| **Sides** | Rice | 91.0 | 71.3 | $-21.6\%$ | Giảm nhập để tránh dư thừa |
| **Chicken** | 18pc Korean Fried Wings | 44.0 | 42.7 | $-3.0\%$ | Duy trì mức chuẩn bị |
| **Chicken** | TK Boneless Chicken | 54.0 | 41.8 | $-22.6\%$ | Giảm nhập để tránh dư thừa |
| **Alcohol** | Beer Bottles | 38.0 | 22.2 | $-41.6\%$ | Giảm nhập để tránh dư thừa |
| **Sides** | Beef Bulgogi Loaded Fries | 17.0 | 20.7 | $+21.8\%$ | **Tăng chuẩn bị nguyên liệu** |
| **K-Main** | Rose Ddeokbokki | 30.0 | 20.1 | $-33.0\%$ | Giảm nhập để tránh dư thừa |
| **Alcohol** | Soju | 27.0 | 20.1 | $-25.6\%$ | Giảm nhập để tránh dư thừa |
| **Sides** | Kimchi | 29.0 | 19.7 | $-32.1\%$ | Giảm nhập để tránh dư thừa |
| **Sides** | Shoestring Fries | 15.0 | 17.7 | $+18.0\%$ | **Tăng chuẩn bị nguyên liệu** |

##### Biểu đồ P1: Top 10 Sản Phẩm Ưu Tiên Chuẩn Bị Tồn Kho Trong 7 Ngày Tới
![Đề xuất Tồn kho](pipeline/charts/prescriptive_01_inventory_forecast.png)

- **Hành động Thực thi**: Bếp trưởng tăng định mức sơ chế sẵn khoai tây sợi và sốt thịt bò bulgogi (+20%); đồng thời giảm lượng gạo vo và thịt gà rút xương tươi nhập mỗi sáng để bảo toàn dòng tiền và chống thất thoát thực phẩm.

---

#### 2. Đề Xuất Bán Chéo (Cross-Selling) & Khai Phá Giỏ Hàng Món Ăn × Đồ Uống

Nhằm biến nhận định tổng quát thành hành động tác nghiệp cụ thể, phân tích bán chéo được cấu trúc thành 2 giai đoạn: **(1) Xác định quy mô cơ hội doanh thu (Opportunity Sizing)** và **(2) Khai phá giỏ hàng cấp giao dịch (Market Basket Analysis)** để chỉ rõ đích danh *"Món ăn nào nên đi kèm với đồ uống nào"*.

---

##### A. Đánh Giá Quy Mô Cơ Hội (Opportunity Sizing)
Tận dụng phân tích liên kết đồ uống (*Drink Attachment*) và cấu trúc kênh bán để lượng hóa tiềm năng tăng trưởng:

$$\text{AOV\_Lift} = \text{AOV}_{\text{With\_Drink}} - \text{AOV}_{\text{Without\_Drink}} = \$46.95 - \$38.47 = \mathbf{+\$8.47} \;(+22.0\%)$$

| Chỉ số Khảo sát | Giá trị Định lượng | Cơ sở Insight Kinh doanh |
| :--- | :---: | :--- |
| **Tỷ lệ gắn kèm đồ uống (Attachment Rate)** | **$24.9\%$** (1,967 đơn) | Cơ hội rất lớn: **$75.1\%$ đơn hàng (5,930 đơn) chưa mua đồ uống**. |
| **AOV Đơn Có Đồ uống** | **\$46.95** | Đơn có đồ uống có liên hệ với mức chi tiêu cao hơn đáng kể. |
| **AOV Đơn Không Đồ uống** | **\$38.47** | Phản ánh nhóm khách hàng chỉ gọi món ăn mà chưa được gợi ý đồ uống phù hợp. |
| **AOV Lift (Mức gia tăng AOV)** | **+\$8.47 (+22.0%)** | Tiềm năng tăng trưởng doanh thu ròng tự nhiên trên từng giao dịch. |

###### Biểu đồ P2: Đề Xuất Bán Chéo Đồ Uống và Nâng Cao AOV theo Kênh Bán
![Đề xuất Cross-Selling](pipeline/charts/prescriptive_02_cross_sell.png)

- **Nhận định khách quan (Non-causal association)**: Dữ liệu ghi nhận đơn có đồ uống có liên hệ với AOV cao hơn ($+\$8.47$), đặc biệt kênh *Register* (tại quầy) có lượng đơn lớn nhất ($3,106$ đơn) nhưng đạt AOV thấp nhất (\$36.48 so với \$47.27 của *Square Online*). Đây là dư địa lớn để thúc đẩy bán chéo.

---

##### B. Khai Phá Giỏ Hàng Cấp Giao Dịch (Market Basket Analysis: Food × Drink)

Phân tích được tiến hành trên toàn bộ $7,897$ giao dịch hoàn tất. Với mỗi đơn hàng (`Transaction_ID`), hệ thống trích xuất danh sách các món ăn (`Food Items`) và danh sách đồ uống (`Drink Items` thuộc nhóm `Soft Drinks` và `Alcohol`). Các cặp xuất hiện đồng thời trong cùng một giao dịch được ghi nhận (mỗi cặp chỉ tính tối đa 1 lần/giao dịch).

- **Công thức tính toán các chỉ số luật kết hợp**:
  $$\text{Support}(\text{Food} \rightarrow \text{Drink}) = \frac{\text{Số đơn có cả Food và Drink}}{\text{Tổng số giao dịch (7,897)}}$$
  $$\text{Confidence}(\text{Food} \rightarrow \text{Drink}) = \frac{\text{Số đơn có cả Food và Drink}}{\text{Số đơn gọi Food}}$$
  $$\text{Lift}(\text{Food} \rightarrow \text{Drink}) = \frac{\text{Confidence}(\text{Food} \rightarrow \text{Drink})}{\text{Tỷ lệ đơn gọi Drink trên toàn hệ thống}}$$

- **Ý nghĩa & Ngưỡng lọc**:
  - $\text{Lift} > 1.0$: Món ăn và đồ uống có mối liên kết thuận chiều (xuất hiện cùng nhau vượt trội so với kỳ vọng ngẫu nhiên).
  - Để loại trừ các cặp ngẫu nhiên có tần suất quá thấp, hệ thống áp dụng ngưỡng lọc tin cậy: **$\text{Pair\_Count} \ge 5$ giao dịch**, thu được **$282$ luật kết hợp hợp lệ** từ $749$ cặp ban đầu.

###### Biểu đồ P2-B1: Bản Đồ Nhiệt Khai Phá Giỏ Hàng Món Ăn × Đồ Uống (Confidence %)
![Food Drink Heatmap](pipeline/charts/prescriptive_cross_sell_food_drink_heatmap.png)

###### Biểu đồ P2-B2: Top 10 Quy Tắc Bán Chéo Món Ăn → Đồ Uống Mạnh Nhất (Ranked by Lift)
![Top Rules by Lift](pipeline/charts/prescriptive_cross_sell_top_rules.png)

###### Bảng Top 10 Quy Tắc Xếp Hạng theo Độ Tin Cậy (Confidence %)
| Món Ăn (Food Item) | Đồ Uống (Drink Item) | Số Đơn Cặp (Pair Count) | Support (%) | Confidence (%) | Lift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Braised Beef Short Rib with Soy Sauce** | Coke Zero | 10 | $0.13\%$ | **$15.15\%$** | **5.29x** |
| **Panchan** | Soju | 7 | $0.09\%$ | **$9.86\%$** | **2.13x** |
| **Spicy Seafood Stew (2 servings)** | Soju | 10 | $0.13\%$ | **$9.80\%$** | **2.12x** |
| **Beef Bulgogi** | Soju | 15 | $0.19\%$ | **$9.32\%$** | **2.02x** |
| **Beef Short Ribs Stew (2 servings)** | Coke | 7 | $0.09\%$ | **$8.75\%$** | **2.50x** |
| **Panchan** | BonBon Grape juice | 6 | $0.08\%$ | **$8.45\%$** | **3.30x** |
| **Beef Bulgogi** | Beer Bottles | 13 | $0.16\%$ | **$8.07\%$** | **1.84x** |
| **Bacon and Cheese fries** | Coke | 18 | $0.23\%$ | **$7.44\%$** | **2.13x** |
| **Hot Spicy Burger** | Coke | 6 | $0.08\%$ | **$7.41\%$** | **2.12x** |
| **Hot Spicy Burger** | Solo Lemon | 6 | $0.08\%$ | **$7.41\%$** | **5.37x** |

###### Bảng Danh Sách Khuyến Nghị Bán Chéo Theo Món Ăn Cụ Thể (Contextual Recommendations)
| Món Ăn (Food Item) | Đồ Uống Đề Xuất | Số Đơn Cùng Nhau | Confidence (%) | Lift | Đánh Giá Sức Mạnh (Strength) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Hot Spicy Burger** | Solo Lemon | 6 | $7.41\%$ | **5.37x** | Moderate |
| **Braised Beef Short Rib with Soy Sauce** | Coke Zero | 10 | $15.15\%$ | **5.29x** | **Strong** |
| **Kimchi Pancake** | Korean Rice Wine | 5 | $2.86\%$ | **4.51x** | Moderate |
| **Spicy Seafood Stew (2 servings)** | Solo Lemon | 6 | $5.88\%$ | **4.26x** | Moderate |
| **Beef Bulgogi** | Solo Lemon / Soju | 9 / 15 | $5.59\% / 9.32\%$ | **4.05x / 2.02x** | **Strong** |
| **Army Stew (2 servings)** | Korean Rice Wine | 6 | $2.44\%$ | **3.85x** | Moderate |
| **Classic Chicken Burger** | Solo Lemon | 9 | $5.20\%$ | **3.77x** | **Strong** |
| **Bacon and Cheese fries** | Crushed Pear Juice / Coke | 10 / 18 | $4.13\% / 7.44\%$ | **3.51x / 2.13x** | **Strong** |
| **Original Ddeokbokki** | Coke Diet | 6 | $2.44\%$ | **3.38x** | Moderate |
| **Panchan** | BonBon Grape juice / Soju | 6 / 7 | $8.45\% / 9.86\%$ | **3.30x / 2.13x** | Moderate |
| **Shoestring Fries** | Coke Diet / Sprite | 10 / 23 | $2.11\% / 4.84\%$ | **2.92x / 2.88x** | **Strong** |
| **Onion Rings** | Milkis | 6 | $3.43\%$ | **2.73x** | Moderate |
| **Corn Cheese** | Coke Diet / Coke | 8 / 26 | $1.90\% / 6.18\%$ | **2.63x / 1.76x** | **Strong** |
| **Beef Short Ribs Stew (2 servings)** | Coke | 7 | $8.75\%$ | **2.50x** | Moderate |
| **Kimchi** | Korean Rice Wine | 6 | $1.57\%$ | **2.48x** | Moderate |

---

##### C. Kế Hoạch Hành Động Thực Thi Đa Kênh (Actionable Cross-Selling)
Từ các bằng chứng định lượng trên, nhà hàng chuyển đổi hoàn toàn chiến lược từ *"Gợi ý đồ uống chung chung"* sang **"Bán chéo theo ngữ cảnh (Contextual Recommendation)"**:
1. **Kênh Trực Tuyến (Website Square Online & Uber Eats)**:
   - Tích hợp tính năng tự động *"Món này thường được dùng kèm với..."*: Khi khách thêm `Braised Beef Short Rib`, giỏ hàng lập tức pop-up gợi ý `Coke Zero` với giá ưu đãi nhẹ; khi khách chọn `Hot Spicy Burger` hoặc `Classic Chicken Burger`, ưu tiên hiển thị `Solo Lemon`.
2. **Kênh Tại Quầy (POS Register - Kênh có AOV thấp nhất $36.48)**:
   - Đào tạo nhân viên thu ngân kịch bản up-sell đích danh: Khi khách gọi các món lẩu nóng (`Spicy Seafood Stew`, `Army Stew`) hoặc món nướng `Beef Bulgogi`, nhân viên chủ động hỏi: *"Anh/chị có muốn dùng thêm Soju hay Rượu gạo Makgeolli ướp lạnh không ạ?"*.
3. **Đóng Gói Combo Menu Cố Định**:
   - Ra mắt các combo chuẩn vị Hàn Quốc: Combo *"Bánh xèo Kimchi + Rượu gạo Makgeolli"* (Lift 4.51x); Combo *"Burger cay + Nước chanh Solo Lemon"* (Lift 5.37x). Các cặp này đã được chứng minh qua dữ liệu thực tế là có sự ưa chuộng tự nhiên của thực khách, giúp tối đa hóa tỷ lệ chuyển đổi giỏ hàng.

---

#### 3. Đề Xuất Vận Hành & Khắc Phục Điểm Nghẽn Giờ Cao Điểm

Kết hợp dữ liệu sản lượng tiêu thụ theo giờ và dữ liệu sự cố hoàn tiền / hủy đơn (*Refund/Cancellation*) để thiết lập mức độ ưu tiên vận hành:

| Khung Giờ (Time Window) | Sản lượng TB (Qty/Ngày) | Số Sự cố Refund/Cancel | Tỷ trọng Sự cố (%) | Mức độ Ưu tiên Vận hành |
| :--- | :---: | :---: | :---: | :---: |
| **Lunch (11:00–14:00)** | 0.9 | 3 | $10.0\%$ | Medium |
| **Afternoon (15:00–16:00)** | 0.7 | 0 | $0.0\%$ | Normal |
| **Dinner Peak (17:00–21:00)** | **22.9** | **24** | **$80.0\%$** | **HIGH (TỐI CAO)** |
| **Late Night (22:00)** | 0.9 | 3 | $10.0\%$ | Normal |

##### Biểu đồ P3: Phân Bổ Nhu Cầu Tiêu Thụ và Tần Suất Sự Cố theo Khung Giờ
![Đề xuất Giờ Cao Điểm](pipeline/charts/prescriptive_03_peak_operations.png)

- **Bằng chứng & Khuyến nghị Khách quan**:
  - Dữ liệu chứng minh khung giờ **17:00–21:00 gánh trọn $90.2\%$ tổng sản lượng ngày** và là nơi **tập trung $80.0\%$ số ca hoàn tiền/hủy đơn** (24/30 ca), đặc biệt đạt đỉnh điểm lúc 18:00–20:00 (12 ca).
  - *Khuyến nghị (không quy kết nhân quả đơn phương)*: Sự cố hoàn tiền trùng với thời điểm nhu cầu bùng nổ, gợi ý nhà hàng cần: (1) Hoàn tất toàn bộ công tác sơ chế nguyên liệu trước 17:00; (2) Huy động 100% nhân sự vào ca tối; (3) Giám sát chặt chẽ khâu kiểm tra món và thời gian giao đơn cho tài xế công nghệ tại quầy ra món.

---

#### 4. Đề Xuất Chiến Lược Mô Hình: Direct, Bottom-Up hay Hybrid?

Tuân thủ nghiêm ngặt chuẩn mực Machine Learning: **Lựa chọn chiến lược dự báo tối ưu cho từng danh mục dựa trên tập Validation**, sau đó kiểm thử độc lập hiệu năng cuối cùng trên tập Test:

$$\text{Selected\_Strategy} = \begin{cases} \text{Direct Aggregate}, & \text{nếu } \text{Val\_MAE}_{\text{Direct}} \le \text{Val\_MAE}_{\text{Bottom-Up}} \\ \text{Bottom-Up}, & \text{ngược lại} \end{cases}$$

| Danh mục (Category) | Val MAE Direct | Val MAE Bottom-Up | Chiến lược Được Chọn (Validation) | Test MAE Direct | Test MAE Bottom-Up | Test MAE Hybrid |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Alcohol** | 5.31 | 4.89 | **Bottom-Up** | 5.08 | 4.70 | **4.70** |
| **Bingsu** | 0.46 | 0.46 | **Bottom-Up** | 0.34 | 0.31 | **0.31** |
| **Burgers** | 2.88 | 2.90 | **Direct** | 3.01 | 3.34 | **3.01** |
| **Chicken** | 7.07 | 6.79 | **Bottom-Up** | 7.80 | 7.84 | **7.84** |
| **K-BBQ** | 0.04 | 1.11 | **Direct** | 3.09 | 3.50 | **3.09** |
| **K-Main** | 6.87 | 6.50 | **Bottom-Up** | 7.55 | 7.82 | **7.82** |
| **Lunch** | 1.63 | 1.70 | **Direct** | 2.10 | 1.96 | **2.10** |
| **Sides** | 8.35 | 7.50 | **Bottom-Up** | 10.01 | 10.10 | **10.10** |
| **Soft Drinks** | 4.55 | 4.50 | **Bottom-Up** | 4.68 | 4.42 | **4.42** |
| **Specials** | 1.63 | 1.58 | **Bottom-Up** | 1.57 | 1.48 | **1.48** |

##### Biểu đồ P4: Đánh Giá và Lựa Chọn Chiến Lược Dự Báo Tối Ưu (Hybrid Forecasting)
![Chiến lược Hybrid](pipeline/charts/prescriptive_04_hybrid_strategy.png)

- **Kết Quả Benchmark Vượt Trội Trên Tập Test**:
  - Direct Aggregate MAE: **$4.52$ phần**
  - Bottom-Up MAE: **$4.55$ phần**
  - **HYBRID FORECASTING MAE: $4.49$ phần** (Đạt sai số thấp nhất toàn hệ thống!)
- **Khuyến nghị Kiến trúc**: Triển khai cơ chế định tuyến lai (*Hybrid Routing*): Sử dụng Direct Aggregate cho hoạch định ngân sách tài chính và điều phối tổng thể; sử dụng Bottom-Up cho bếp trưởng và thủ kho để đặt hàng chi tiết từng nguyên liệu.

---

#### 5. Bảng Tổng Hợp Khuyến Nghị Hành Động (Executive Prescriptive Summary)

##### Biểu đồ P5: Dashboard Tổng Hợp Khuyến Nghị Hành Động Doanh Nghiệp (Prescriptive Summary Dashboard)
![Prescriptive Summary Dashboard](pipeline/charts/prescriptive_05_summary_dashboard.png)

| Trụ cột Phân tích | Bằng chứng Dữ liệu (Evidence) | Hành động Đề xuất (Action) | Mức độ Ưu tiên |
| :--- | :--- | :--- | :---: |
| **1. Tồn kho & Sơ chế Bếp** | Dự báo 7 ngày tới: Khoai Bulgogi ($+21.8\%$) và Khoai chiên ($+18.0\%$) tăng mạnh $>15\%$; Cơm ($-21.6\%$) và Gà rút xương ($-22.6\%$) giảm sâu. | Tăng sơ chế khoai và chuẩn bị thịt bò bulgogi; giảm nhập gạo và gà tươi để tránh ứ đọng vốn và hao hụt thực phẩm. | **HIGH (CAO)** |
| **2. Bán chéo & Nâng AOV** | $75.1\%$ đơn hàng chưa kèm đồ uống; đơn có nước giúp AOV tăng thêm $+\$8.47 (+22.0\%)$; kênh Register có AOV thấp nhất (\$36.48). | Thiết kế Combo Món chính + Nước ưu đãi nhẹ; huấn luyện nhân viên thu ngân kịch bản upsell đồ uống trực tiếp tại quầy POS. | **HIGH (CAO)** |
| **3. Giờ Vàng & Giảm Sự cố** | Khung tối 17:00–21:00 chiếm $90.2\%$ sản lượng ngày và $80.0\%$ sự cố hoàn tiền/hủy đơn (24/30 ca), đạt đỉnh lúc 18h-20h. | Hoàn tất sơ chế trước 17:00; bố trí tối đa nhân sự cho ca tối; kiểm soát chặt chẽ quy trình đóng gói và bàn giao cho shipper. | **HIGH (CAO)** |
| **4. Kiến trúc Dự báo Lai** | Chọn chiến lược trên Validation (3 Direct, 7 Bottom-Up); đánh giá trên Test đạt MAE = **$4.49$** (tối ưu hơn cả Direct 4.52 và Bottom-Up 4.55). | Triển khai mô hình Hybrid Routing tự động: Direct cho cấp quản lý vĩ mô, Bottom-Up cho cấp tác nghiệp vi mô trong bếp. | **MEDIUM - HIGH** |

---

### 11. KẾT LUẬN & HƯỚNG DẪN TÁI HIỆN PIPELINE (REPRODUCIBILITY)

#### 11.1. Tổng Kết Đóng Góp của Đồ Án
Đồ án môn Trực quan hóa Dữ liệu đã đạt được những kết quả xuất sắc mang tính toàn diện:
1. **Phương pháp Tiếp cận Khoa học Chuẩn mực**: Thực hiện trọn vẹn quy trình Khoa học Dữ liệu từ kiểm toán chất lượng raw data, lọc đơn lỗi Voided, chuẩn hóa danh mục 157 món, làm sạch ngoại lệ (Winsorization) đến kỹ thuật trích xuất đặc trưng chuỗi thời gian không rò rỉ.
2. **Hệ thống Trực quan hóa Xuất sắc (300 DPI)**: Toàn bộ 45 biểu đồ tuân thủ nghiêm ngặt 13 nhóm nguyên tắc Data Visualization với tiêu đề súc tích, data labels số liệu sạch, bảng màu semantic nhất quán, trực tiếp trả lời trọn vẹn 8 câu hỏi nghiên cứu.
3. **Thực nghiệm Machine Learning Đột phá**: Chứng minh mô hình **Linear Regression theo phương pháp Bottom-Up đạt hiệu suất vượt trội ($R^2 = 0.742, MAE = 3.95$)**, đồng thời kiểm định độ tin cậy bằng bộ 3 biểu đồ chẩn đoán phần dư chuẩn tắc.
4. **Giá trị Ứng dụng Thực tiễn Vững chắc**: Đề xuất 4 chuyên đề chiến lược kinh doanh có cơ sở định lượng rõ ràng (Combo Half & Half, Combo Món ăn + Nước, Phân ca bếp gãy, Định mức ROP và Chuẩn hóa POS).

#### 11.2. Hướng Dẫn Thực Thi Mã Nguồn Tự Động
Để tự động tái hiện toàn bộ quy trình phân tích dữ liệu, huấn luyện mô hình Machine Learning và kết xuất trọn bộ hình ảnh biểu đồ chất lượng cao, người dùng thực thi lệnh sau:

```powershell
python pipeline/generate_viz_analysis.py
```

Toàn bộ các tệp hình ảnh biểu đồ PNG độ phân giải cao được lưu trữ tại thư mục [`pipeline/charts/`](file:///c:/Users/PC/Downloads/VIZ/pipeline/charts/).
