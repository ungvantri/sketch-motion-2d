# KHỚP TỰ ĐỘNG: Độ chính xác của gợi ý khớp

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | KHỚP TỰ ĐỘNG, kiểm thử tự động bằng `tools/run_experiments.py`, ngày 2026-12-20 |
| Dữ liệu đầu vào | Nhân vật mẫu dang tay, 3 điều kiện ảnh |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.0.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Các khớp gợi ý lệch ít để người dùng chỉ cần chỉnh nhẹ. |
| Kết luận | Đạt với nhân vật dang tay, đối xứng, nhìn chính diện (sai số so với vị trí do người vẽ mẫu chọn). Kết quả gần như giống nhau ở cả ba điều kiện vì phép đo chỉ dựa trên hình bao của mặt nạ. Chưa kiểm tra tư thế khác hoặc hình vẽ tay thật. |

## Kết quả quan sát

| Dữ liệu | Sai số trung bình (px) | Sai số lớn nhất (px) |
| --- | --- | --- |
| Ảnh sạch | 1.3 | 2.8 (elbow_l) |
| Ảnh chụp có bóng và nhiễu (đã tiền xử lý) | 1.3 | 2.8 (elbow_l) |
| Bút chì nhạt, bóng và nhiễu (đã tiền xử lý) | 1.3 | 2.8 (elbow_l) |

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
