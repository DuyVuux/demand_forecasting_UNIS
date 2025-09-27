### Vấn đề
- Dữ liệu giao dịch hiện có tương đối đầy đủ và chính xác ở mức SKU/Date/Branch/Category, đã được chuẩn hóa lịch ngày, thêm thông tin DayType, Julian Day, LunarDate theo notebook xử lý hiện có.
- Tuy nhiên, nhiều yếu tố ngoại lai giai đoạn 2023–2025 (biến động bất động sản, đầu tư công, chi phí năng lượng/nguyên liệu, cạnh tranh nhập khẩu, thay đổi xu hướng thiết kế, kênh phân phối, thời tiết/mùa vụ, lãi suất – sức mua) chưa được số hóa và feature hóa trong dữ liệu. Nếu mô hình chỉ dựa vào nội sinh, rủi ro bias có hệ thống (đặc biệt over-forecast khi thị trường suy giảm) sẽ cao.

### Scope & KPI
- Scope dự báo
  - Granularity:
    - Chuẩn điều hành: Category × Region × Week (mức độ ổn định, đủ dữ liệu để tối ưu WAPE/Bias).
    - Chi tiết trọng điểm: Top-SKU chiến lược × Region × Week (cho danh mục chủ lực, kiểm soát CSL).
    - Channel: bổ sung nếu dữ liệu kênh ổn định (Category × Region × Channel × Week).
  - Region: Bắc, Trung, Nam (mapping theo Region/BranchCode).
  - Horizon: 3, 6 và 12 tháng rolling.
  - Frequency: Weekly (cho S&OP), roll-up Monthly cho Finance.
- KPI mục tiêu và định nghĩa
  - Accuracy
    - MAPE: average of |(F − A)/A| (loại trừ A = 0; dùng sMAPE ở SKU nhỏ).
    - WAPE: Σ|F − A| / ΣA (ổn định hơn ở aggregate level; KPI chính ở Category × Region).
    - Bias: Σ(F − A)/ΣA. Dương = over-forecast; âm = under-forecast.
  - Service Level
    - Cycle Service Level (CSL): % tuần/đơn hàng không thiếu hàng.
- Ngưỡng mục tiêu (khởi tạo – sẽ refine sau baseline)
  - WAPE ≤ 20–25% ở Category × Region; Bias trong [-5%, +2%] (ưu tiên under-forecast nhẹ theo chiến lược tồn kho); CSL ≥ 92–95% với danh mục chủ lực.
- Quy tắc tính KPI
  - Thống nhất aggregation theo Week, trọng số theo volume; xử lý zero-demand; chuẩn hóa lịch lễ/tết; đo KPI đa cấp (SKU/Category/Region/Total) với KPI điều hành chính ở Category × Region.

### Yếu tố ngoại lai 2023–2025 (liệt kê & tác động)
- Thị trường bất động sản: suy giảm 2023, phục hồi không đồng đều 2024–2025 → cầu thực tế thấp hơn lịch sử; mô hình naive/seasonal dễ over-forecast.
- Đầu tư công/hạ tầng: giải ngân tăng theo khu vực/đoạn tuyến → cầu tăng cục bộ; dễ under-forecast ở Region hưởng lợi nếu không có feature.
- Chi phí năng lượng/nguyên liệu (khí, than, điện, bột đá, phụ gia): biến động giá → điều chỉnh giá bán, co giãn cầu theo giá → bias âm/dương nếu không có biến giá/khuyến mãi.
- Cạnh tranh nhập khẩu/thuế/tỷ giá: hàng giá rẻ kích hoạt chiến tranh giá → thay thế mix sản phẩm; thiếu feature cạnh tranh → over-forecast danh mục bị thay thế.
- Xu hướng thiết kế/kích thước/bề mặt: vòng đời mẫu nhanh (60x60, 80x80, bóng/mờ, màu) → cannibalization/substitution không được mô hình hóa → over-forecast SKU cũ.
- Kênh phân phối/khuyến mãi: tái cơ cấu đại lý, chương trình khuyến mãi theo mùa → dịch chuyển nhu cầu theo thời gian/kênh.
- Mùa vụ – Tết – thời tiết: ngày lễ dài, mưa bão miền Trung, cao điểm xây dựng Q2–Q4 → phase-shift nếu lịch không chuẩn hóa.
- Tài chính vĩ mô/tiêu dùng: lãi suất, thu nhập khả dụng, tâm lý thận trọng → giảm tốc nhu cầu đột ngột.
- Quy định môi trường/sản xuất: hạn ngạch/chuẩn phát thải → ảnh hưởng công suất/chi phí, gián tiếp tới cầu.

### Khuyến nghị (gắn với thực tế tồn kho cao)
- Chiến lược sai số bất đối xứng: chấp nhận under-forecast nhẹ, tránh over-forecast.
  - Thiết lập penalty bất đối xứng trong đánh giá mô hình: cost_over > cost_under.
  - Mục tiêu Bias: [-5%, +2%]. Nếu Bias > +2% liên tiếp 4–8 tuần, áp giảm forecast multiplier tự động 2–5% ở Category đó.
- KPI điều hành
  - Ưu tiên WAPE ở Category × Region làm KPI chính; theo dõi Bias hàng tuần và rolling 4-week; CSL cho danh mục chủ lực.
  - Báo cáo Pareto: Top-10 Category/Region tạo 80% lỗi WAPE và giá trị over-forecast.
- Baseline forecast
  - Baseline-1: Seasonal Naive (same week last year) sau chuẩn hóa Tết/lễ.
  - Baseline-2: ETS/Seasonal Moving Average (window 4–8 tuần) với damped trend.
  - Chọn Baseline-2 làm chuẩn so sánh; áp  Forecast Guardrails: clamp theo P10–P90 lịch sử đã hiệu chỉnh để tránh outlier over-forecast.
- Ngoại lai & Feature hóa
  - Calendar enrich: Tết/lễ/DayType, thời tiết/mưa bão theo Region; Week-of-year.
  - Price/Promo proxy: cờ khuyến mãi/kênh; nếu thiếu, dùng dummy các giai đoạn khuyến mãi lớn.
  - Chỉ báo BĐS/đầu tư công theo quý (độ trễ) ở aggregate level.
- Chính sách tồn kho
  - Gắn forecast với mục tiêu Days of Supply; danh mục chậm quay: áp hệ số giảm 5–10% so với baseline; danh mục chiến lược: giữ nguyên hoặc giảm ≤3%.
- Quy trình vận hành
  - Thiết lập S&OP monthly; weekly override do Sales/SCM trong biên độ ±10% kèm justification.
  - Post-mortem hàng tháng: review WAPE/Bias/giá trị tồn kho; hành động khắc phục theo vùng/danh mục.

### Deliverables (kết thúc Phase A)
- Project Charter
  - Mục tiêu: WAPE ≤ 22% (Category × Region) trong 12 tuần; Bias trong [-5%, +2%]; CSL ≥ 92% danh mục chủ lực; giảm tồn kho chậm quay ≥ 10% sau 1 quý.
  - Phạm vi: Category × Region (weekly), Top-SKU chiến lược; horizon 3/6/12 tháng.
  - Tổ chức & Vai trò: Sponsor (CEO/COO), Owner (Head of SCM), Data (Analytics), Sales, Marketing, Finance; RACI cho phê duyệt/override.
- Scope & Timeline
  - Tuần 1–2: Workshop đa phòng ban; khóa định nghĩa KPI/công thức; chuẩn hóa calendar; chốt scope dữ liệu.
  - Tuần 3–4: Tính baseline (Seasonal MA/ETS) + báo cáo KPI initial.
  - Tuần 5–8: Thử nghiệm mô hình nâng cao nếu cần; thiết lập guardrails; vận hành S&OP.
- KPI & Baseline
  - Tài liệu định nghĩa KPI (MAPE/WAPE/Bias/CSL), quy tắc tính, level đo lường, xử lý zero-demand.
  - Báo cáo baseline vs actual 12–24 tuần gần nhất theo Category × Region.
  - Ngưỡng cảnh báo over-forecast, cơ chế auto-downweight.

### Kết luận
- Phase A được coi là hoàn tất khi: Project Charter, Scope & Timeline rõ ràng; công thức KPI thống nhất và được các phòng ban đồng thuận; baseline đã tính và chấp thuận; KPI được thiết kế bất đối xứng để giảm rủi ro over-forecast, phù hợp bối cảnh tồn kho cao của công ty.