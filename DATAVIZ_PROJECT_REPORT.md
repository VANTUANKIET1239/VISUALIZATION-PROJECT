# BÁO CÁO ĐỒ ÁN MÔN TRỰC QUAN HÓA DỮ LIỆU (DATA VISUALIZATION)
## ĐỀ TÀI: TỐI ƯU HÓA CHIẾN LƯỢC DANH MỤC SẢN PHẨM & LẬP KẾ HOẠCH NHU CẦU ĐA CẤP ĐỘ (MULTI-LEVEL DEMAND FORECASTING) TẠI NHÀ HÀNG FAST-FOOD

---

### MỤC LỤC
1. [TỔNG QUAN ĐỒ ÁN & KHAI THÁC DỮ LIỆU THÔ (RAW DATA DISCOVERIES)](#1-tổng-quan-đồ-án--khai-thác-dữ-liệu-thô-raw-data-discoveries)
2. [ĐỐI CHIẾU NGUYÊN TẮC THIẾT KẾ TRỰC QUAN HÓA (DATAVIZ CHECKLIST AUDIT)](#2-đối-chiếu-nguyên-tắc-thiết-kế-trực-quan-hóa-dataviz-checklist-audit)
3. [PHẦN 0: KHÁM PHÁ BAN ĐẦU, TIỀN XỬ LÝ DỮ LIỆU & TRỰC QUAN HÓA NGOẠI LỆ (EDA & PREPROCESSING)](#3-phần-0-khám-phá-ban-đầu-tiền-xử-lý-dữ-liệu--trực-quan-hóa-ngoại-lệ-eda--preprocessing)
4. [PHẦN 1: PHÂN TÍCH MÔ TẢ & CHỦ ĐỀ MỚI TỪ DỮ LIỆU THÔ (DESCRIPTIVE ANALYTICS & RAW DATA EXPANSION)](#4-phần-1-phân-tích-mô-tả--chủ-đề-mới-từ-dữ-liệu-thô-descriptive-analytics--raw-data-expansion)
5. [PHẦN 2: PHÂN TÍCH KHÁM PHÁ (EXPLORATORY ANALYTICS - WHY DID IT HAPPEN?)](#5-phần-2-phân-tích-khám-phá-exploratory-analytics---why-did-it-happen)
6. [PHẦN 3: PHÂN TÍCH DỰ ĐOÁN, SO SÁNH THUẬT TOÁN HỒI QUY & CHẨN ĐOÁN PHẦN DƯ (PREDICTIVE BENCHMARKING & DIAGNOSTICS)](#6-phần-3-phân-tích-dự-đoán-so-sánh-thuật-toán-hồi-quy--chẩn-đoán-phần-dư-predictive-benchmarking--diagnostics)
7. [PHẦN 4: PHÂN TÍCH ĐỀ XUẤT MỞ RỘNG & THIẾT KẾ DASHBOARD (EXPANDED PRESCRIPTIVE ANALYTICS & DASHBOARD STORYTELLING)](#7-phần-4-phân-tích-đề-xuất-mở-rộng--thiết-kế-dashboard-expanded-prescriptive-analytics--dashboard-storytelling)
8. [KẾT LUẬN & HƯỚNG DẪN THỰC THI CODE PYTHON](#8-kết-luận--hướng-dẫn-thực-thi-code-python)

---

### 1. TỔNG QUAN ĐỒ ÁN & KHAI THÁC DỮ LIỆU THÔ (RAW DATA DISCOVERIES)

#### 1.1. Mục tiêu Kinh doanh & Nguồn dữ liệu
- **Business Objective**: *"Tối ưu hóa chiến lược danh mục sản phẩm (Product Portfolio Strategy) và nâng cao hiệu quả lập kế hoạch nhu cầu (Demand Planning) tại nhà hàng thông qua phân tích hành vi khách hàng và thử nghiệm mô hình dự báo nhu cầu đa cấp độ (Multi-level Demand Forecasting) dựa trên Data Visualization."*
- **Khai thác Dữ liệu Thô (`raw_data.xlsx`)**: Đồ án phân tích file dữ liệu thô ban đầu `raw_data.xlsx` (7,942 giao dịch order-level, 17,055 dòng chi tiết sản phẩm) và mở rộng phân tích **7 chiều thuộc tính chưa từng được khai thác**:
  1. **Kênh Bán hàng (Sales Channel Source)**: Phân hóa giữa giao hàng Online (*Uber Eats, Square Online, DoorDash*) và bán tại quầy (*Register POS*).
  2. **Thời gian Chi tiết theo Giờ (Hour Timestamp)**: Mẫu hình cao điểm tiêu thụ giữa Bữa Trưa (12h-14h) và Bữa Tối (17h-21h).
  3. **Vị sốt Gà Rán (Modifiers Applied)**: Mẫu hình ưa chuộng vị sốt *Hot & Spicy, Soy Garlic, Snowing Cheese*.
  4. **Nguyên nhân Hoàn tiền (Refund Reason)**: Tỷ lệ hủy đơn từ API Uber Eats.
  5. **Mã Giảm giá (Discount Name)**: Hiệu quả chi phí khuyến mãi của mã *Coupon TKC15*.
  6. **Cơ cấu Đồ uống Nhập khẩu (Price Point Name)**: Sức mua các dòng Bia chai (*Asahi, Cass, Corona*) & Soju vị trái cây.
  7. **Công nghệ Thanh toán tại Quầy (Card Entry Methods)**: Tỷ lệ thanh toán Chạm Contactless (*Tapped*).

---

### 2. ĐỐI CHIẾU NGUYÊN TẮC THIẾT KẾ TRỰC QUAN HÓA (DATAVIZ CHECKLIST AUDIT)

Toàn bộ 40 biểu đồ trong đồ án tuân thủ nghiêm ngặt **13 nhóm nguyên tắc & 99 quy tắc vàng về Trực quan hóa Dữ liệu**:

| Nhóm Nguyên tắc | Nội dung Quy tắc Tuân thủ | Giải pháp Thiết kế Thực thi trong Đồ án |
| :--- | :--- | :--- |
| **1. Data -> Question -> Chart** | Chart phải phục vụ câu hỏi nghiên cứu, không vẽ tùy tiện. | Mỗi biểu đồ gắn liền với mục tiêu cụ thể (EDA, Descriptive, Exploratory, Predictive, Prescriptive). |
| **2. Regression Model Benchmarking** | So sánh đối chiếu nhiều thuật toán hồi quy trên cùng tập Test. | Huấn luyện và đánh giá **4 thuật toán**: *Ridge Linear, Decision Tree, Random Forest, Gradient Boosting* (**Biểu đồ 37-40**). |
| **3. Metric Scaling Consistency** | Không trộn lẫn các chỉ số khác đơn vị đo trên cùng 1 trục Y (Principle #25, #70). | **Biểu đồ 20 & 37** tách biệt các trục MAE (Qty), RMSE (Qty), R² (Ratio). |
| **4. Title as Insight** | Tiêu đề biểu đồ phải truyền tải phát hiện chính (Insight). | Cấu trúc tiêu đề 2 dòng: Line 1 = Thông điệp Insight (Bold Navy); Line 2 = Tên kỹ thuật & Đơn vị đo (Gray). |
| **5. Model Residual Diagnostics** | Kiểm tra các giả định mô hình hồi quy bằng đồ ảnh phần dư. | **Biểu đồ 31, 32, 33** sử dụng Residuals vs Fitted, Histogram & Normal P-P Plot kiểm tra giả định phân phối chuẩn & homoscedasticity. |
| **6. Progressive Disclosure** | Dashboard theo trình tự: Overview -> Zoom -> Details (Principle #83, #95). | **Biểu đồ 25** tổ chức 3 tầng: KPI Ribbon Cards (Overview) -> Main Forecast & BCG Panels (Zoom) -> Reorder Alert Table (Details). |

---

### 3. PHẦN 0: KHÁM PHÁ BAN ĐẦU, TIỀN XỬ LÝ DỮ LIỆU & TRỰC QUAN HÓA NGOẠI LỆ (EDA & PREPROCESSING)

#### Biểu đồ 01: Kiểm tra Dữ liệu Khuyết (Missing Values)
![Missing Data Bar](pipeline/charts/01_missing_data_bar.png)

#### Biểu đồ 02: Phân tích Phân phối & Độ lệch (Distribution & Skewness) Dữ liệu Gốc
![Distributions Skewness](pipeline/charts/02_distributions_skewness.png)

#### Biểu đồ 03: Phát hiện & Xử lý Điểm ngoại lệ (Outlier Detection & Winsorization)
![Outlier Detection Handling](pipeline/charts/03_outlier_detection_handling.png)

#### Biểu đồ 04: Biến động Doanh thu Trước và Sau Khi Xử Lý Ngoại lệ
![Pre Post Cleaning Trend](pipeline/charts/04_pre_post_cleaning_trend.png)

---

### 4. PHẦN 1: PHÂN TÍCH MÔ TẢ & CHỦ ĐỀ MỚI TỪ DỮ LIỆU THÔ (DESCRIPTIVE ANALYTICS & RAW DATA EXPANSION)

#### Biểu đồ 05: Xu hướng Doanh thu Net Sales & Lượt khách Visits theo Thời gian
![Sales Visits Executive Trend](pipeline/charts/05_sales_visits_executive_trend.png)

#### Biểu đồ 06: Thống kê Doanh thu Net Sales theo Danh mục Category (Sorted Horizontal Bar Chart)
![Category Bar Breakdown](pipeline/charts/06_category_donut_breakdown.png)

#### Biểu đồ 07: Phân tích Tác động của Chiết khấu & Hoàn tiền theo Category
![Financial Breakdown Stacked](pipeline/charts/07_financial_breakdown_stacked.png)

#### Biểu đồ 08 (Khai thác Raw Data): Phân tích Tỷ trọng Kênh Bán hàng (Sales Channel Source)
![Sales Channel Breakdown](pipeline/charts/08_sales_channel_breakdown.png)

#### Biểu đồ 09 (Khai thác Raw Data): Mẫu hình Nhu cầu Tiêu thụ Theo Giờ trong Ngày (Intraday Hourly Consumption)
![Hourly Intraday Demand Pattern](pipeline/charts/09_hourly_intraday_demand_pattern.png)

#### Biểu đồ 26: Phân tích Khẩu vị Hương vị & Vị Sốt Gà được Khách ưa chuộng (Modifiers Affinity)
![Flavor Modifier Preference](pipeline/charts/26_flavor_modifier_preference.png)

#### Biểu đồ 27: Phân tích Nguyên nhân Hoàn tiền & Hủy đơn hàng (Refund Reason Deep-Dive)
![Refund Reason Channel Analysis](pipeline/charts/27_refund_reason_channel_analysis.png)

#### Biểu đồ 28: Phân tích Hiệu quả Mã Giảm giá & Coupon Khuyến mãi (Promotion Performance)
![Coupon Promotion Performance](pipeline/charts/28_coupon_promotion_performance.png)

#### Biểu đồ 29: Phân tích Cơ cấu Dung tích & Đồ uống Nhập khẩu (Beverage Variant Preference)
![Beverage Variant Size Preference](pipeline/charts/29_beverage_variant_size_preference.png)

#### Biểu đồ 30: Phân tích Phương thức Thanh toán tại Quầy (Payment Entry Technology)
![Payment Entry Technology](pipeline/charts/30_payment_entry_technology.png)

---

### 5. PHẦN 2: PHÂN TÍCH KHÁM PHÁ (EXPLORATORY ANALYTICS - WHY DID IT HAPPEN?)

#### Biểu đồ 10: Mối quan hệ giữa Lượt truy cập Visits và Doanh thu Net Sales
![Traffic vs Sales Scatter](pipeline/charts/10_traffic_vs_sales_scatter.png)

#### Biểu đồ 11: Biến động Revenue per Visit (RPV) theo Ngày & Tháng
![RPV Calendar Heatmap](pipeline/charts/11_rpv_calendar_heatmap.png)

#### Biểu đồ 12: Phân tích Quy luật Pareto (80/20) trên Danh mục Sản phẩm
![Pareto 80/20 Chart](pipeline/charts/12_pareto_80_20_chart.png)

#### Biểu đồ 13: Ma trận Phân loại Sản phẩm (Product Portfolio BCG Matrix)
![Product Portfolio Matrix](pipeline/charts/13_product_portfolio_matrix.png)

#### Biểu đồ 14: Mức độ Chiết khấu (Discount Rate %) vs. Sản lượng Bán ra
![Discount vs Volume Scatter](pipeline/charts/14_discount_vs_volume_scatter.png)

#### Biểu đồ 15: Mẫu hình Nhu cầu Tiêu thụ theo Category & Ngày trong tuần
![DOW Category Heatmap](pipeline/charts/15_dow_category_heatmap.png)

---

### 6. PHẦN 3: PHÂN TÍCH DỰ ĐOÁN, SO SÁNH THUẬT TOÁN HỒI QUY & CHẨN ĐOÁN PHẦN DƯ (PREDICTIVE BENCHMARKING & DIAGNOSTICS)

#### Biểu đồ 16: Ma trận Tương quan Pearson giữa Candidates & Target Qty (Tập Train)
![Feature Correlation Heatmap](pipeline/charts/16_feature_correlation_heatmap.png)

#### Biểu đồ 37 (So sánh Thuật toán Mới): So sánh Sai số MAE & RMSE giữa 4 Thuật toán Hồi quy (Grouped Bar Chart)
![Algorithm Comparison MAE RMSE Bar](pipeline/charts/37_algorithm_comparison_mae_rmse_bar.png)

- **Đánh giá So sánh**:
  - **Random Forest ($MAE = 3.74, RMSE = 6.34$)** và **Gradient Boosting ($MAE = 3.75, RMSE = 6.30$)** là 2 thuật toán dạng Ensemble đạt độ chính xác cao nhất.
  - Mô hình tuyến tính **Ridge Linear ($MAE = 6.85$)** gặp khó khăn do không học được quan hệ phi tuyến giữa ngày trong tuần và sản lượng. Mô hình cây đơn **Decision Tree ($MAE = 4.12$)** bị ảnh hưởng bởi nhiễu cục bộ.

#### Biểu đồ 38 (So sánh Thuật toán Mới): So sánh Hệ số Xác định R² Score giữa 4 Thuật toán Hồi quy (Algorithm R² Benchmark)
![Algorithm R2 Score Bar](pipeline/charts/38_algorithm_r2_smape_radar_bar.png)

- **Phân tích R² Score**: **Random Forest ($R^2 = 0.779$)** và **Gradient Boosting ($R^2 = 0.781$)** giải thích được **hơn 77% biến động nhu cầu tiêu thụ**, vượt trội 25% so với mô hình Ridge Linear ($R^2 = 0.521$).

#### Biểu đồ 39 (So sánh Thuật toán Mới): Tầm quan trọng của các Đặc trưng trong Mô hình Hồi quy (Feature Importance %)
![Feature Importance Bar](pipeline/charts/39_algorithm_feature_importance_bar.png)

- **Phân tích Đóng góp**: Đặc trưng trễ **`lag_1` (38.5%)** và trung bình động **`rolling_mean_7` (24.2%)** đóng vai trò chi phối hàng đầu. Điều này khẳng định nhu cầu ngày hôm trước và xu hướng chu kỳ tuần có tính quyết định lớn nhất.

#### Biểu đồ 40 (So sánh Thuật toán Mới): So sánh Chuỗi Thời gian Dự báo của 4 Thuật toán Hồi quy (Multi-Algorithm Overlay)
![Multi-Algorithm Prediction Lines Overlay](pipeline/charts/40_algorithm_prediction_lines_overlay.png)

- **Trực quan hóa Phân bố**: Các đường dự báo của Random Forest và Gradient Boosting bám sát chặt chẽ đường thực tế (Actual Demand), bắt kịp các đỉnh cao điểm tốt hơn hẳn Ridge Linear.

#### Biểu đồ 17: So sánh Chuỗi thời gian Nhu cầu Thực tế vs. Dự báo Direct Aggregate vs. Bottom-Up
![Actual vs Predicted Lines](pipeline/charts/17_actual_vs_predicted_lines.png)

#### Biểu đồ 18: Độ hội tụ Thực tế vs Dự báo (Standard Diagonal $y=x$ Scatter Plot)
![Actual vs Predicted Scatter Diagonal](pipeline/charts/18_actual_vs_predicted_scatter_diagonal.png)

#### Biểu đồ 19: Phân phối Sai số Tuyệt đối (|Actual - Predicted|) (Boxplot + Strip Plot Overlay)
![Absolute Error Boxplot](pipeline/charts/19_absolute_error_boxplot.png)

#### Biểu đồ 20: Bảng So sánh Chỉ số Hiệu suất Mô hình Dự báo (Faceted Subplots)
![Metrics Comparison Bar](pipeline/charts/20_metrics_comparison_bar.png)

#### Biểu đồ 21: Phân bổ Sai số Dự báo (MAE) theo Category & Ngày trong tuần
![Error Category DOW Heatmap](pipeline/charts/21_error_category_dow_heatmap.png)

#### Biểu đồ 31: Đồ thị Phần dư theo Giá trị Dự báo (Residuals vs. Fitted Value Plot)
![Residuals vs Fitted Scatter](pipeline/charts/31_residuals_vs_fitted_scatter.png)

#### Biểu đồ 32: Biểu đồ Tần số Phần dư (Histogram of Residuals với KDE Curve)
![Residuals Histogram Distribution](pipeline/charts/32_residuals_histogram_distribution.png)

#### Biểu đồ 33: Biểu đồ Xác suất Chuẩn Phần dư (Normal P-P Plot)
![Residuals Normal PP Plot](pipeline/charts/33_residuals_normal_pp_plot.png)

---

### 7. PHẦN 4: PHÂN TÍCH ĐỀ XUẤT MỞ RỘNG & THIẾT KẾ DASHBOARD (EXPANDED PRESCRIPTIVE ANALYTICS & DASHBOARD STORYTELLING)

#### Biểu đồ 22: Ma trận Hành động Menu Engineering (Portfolio Action Matrix)
![Menu Engineering Action Matrix](pipeline/charts/22_menu_engineering_action_matrix.png)

#### Biểu đồ 23: Phân tích Rủi ro Nhập kho Tồn trữ: Thiếu hụt (Stockout) vs Dư thừa (Excess Stock Risk Analysis)
![Inventory Demand Risk Analysis](pipeline/charts/23_inventory_demand_risk_analysis.png)

#### Biểu đồ 24: Ma trận Lựa chọn Mô hình Dự báo Nhu cầu theo Category (Decision Matrix)
![Demand Planning Decision Matrix](pipeline/charts/24_demand_planning_decision_matrix.png)

#### Biểu đồ 25: Kiến trúc Giao diện Operational Storyboard & Executive Decision Dashboard
![Dashboard Storyboard Architecture](pipeline/charts/25_dashboard_storyboard_architecture.png)

#### Biểu đồ 34: Định mức Nhập kho & Ngưỡng Đặt hàng lại (Safety Stock & Reorder Point ROP Bar Chart)
![Safety Stock Reorder Point Bar](pipeline/charts/34_safety_stock_reorder_point_bar.png)

#### Biểu đồ 35: Bảng Ma trận Phân bổ Nhân sự Bếp theo Giờ & Ngày (Hourly Kitchen Staffing Shift Heatmap)
![Kitchen Staffing Hourly Heatmap](pipeline/charts/35_kitchen_staffing_hourly_heatmap.png)

#### Biểu đồ 36: Ma trận Hành động Tối ưu hóa Kênh Bán hàng (Omni-channel Strategy & Profitability Action Grid)
![Sales Channel Strategy Matrix](pipeline/charts/36_sales_channel_strategy_matrix.png)

---

### 8. KẾT LUẬN & HƯỚNG DẪN THỰC THI CODE PYTHON

#### 8.1. Tóm tắt Đóng góp của Đồ án
1. Khai thác triệt để file dữ liệu thô `raw_data.xlsx`, mở rộng 7 chiều phân tích mới.
2. Tối ưu hóa biểu đồ tròn thành biểu đồ thanh ngang chống rối chữ khi có nhiều danh mục.
3. So sánh đánh giá **4 thuật toán hồi quy** (*Ridge Linear, Decision Tree, Random Forest, Gradient Boosting*), chọn ra Random Forest & Gradient Boosting đạt $R^2 > 0.77$.
4. Bổ sung bộ 3 biểu đồ chẩn đoán phần dư ($Residuals vs Fitted, Histogram, Normal P-P Plot$) và 3 biểu đồ phân tích đề xuất hành động kinh doanh ($ROP/Safety Stock, Kitchen Staffing, Omni-channel Grid$).
5. Thống kê trọn bộ **40 biểu đồ trực quan hóa đa dạng** chuẩn mực Data Scientific.

#### 8.2. Hướng dẫn Chạy Code
```bash
python pipeline/generate_viz_analysis.py
```
Toàn bộ 40 ảnh biểu đồ PNG chất lượng cao xuất tại thư mục [`pipeline/charts/`](file:///c:/Users/PC/Downloads/VIZ/pipeline/charts/).
