# GAME: Chạy tích hợp hai trò chơi

| Nội dung | Ghi nhận |
| --- | --- |
| Ca kiểm tra | GAME, kiểm thử tự động bằng `tools/experiments/benchmark.py`, ngày 2026-12-22 |
| Dữ liệu đầu vào | Nhân vật mẫu, bot tự chơi |
| Môi trường | Python 3.12.10, NumPy 2.5.4, OpenCV 5.1.0; CPU: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel; 12 luồng; hệ điều hành Windows |
| Cách tái hiện | `python -m tools.experiments.benchmark` |
| Kết quả mong đợi | Hai game chạy hết thời gian, điểm và va chạm cập nhật đúng. |
| Kết luận | Đạt về mặt tích hợp. Chưa thử với người chơi thật. |

## Kết quả quan sát

Người chơi tự động (bot) có tốc độ tay hữu hạn (22 px/khung) chơi 600 khung (20 giây ở 30 FPS) ở game đập chuột và 900 khung (30 giây) ở game vượt chướng ngại vật.

| Game | Kết quả của bot |
| --- | --- |
| Đập chuột | 153 điểm |
| Vượt chướng ngại vật | né 14 vật cản, va chạm 2 lần |

Bot chỉ để kiểm thử vòng lặp ứng dụng khi không có người chơi, không phản ánh khả năng của người chơi thật.

![Màn hình game](man_hinh_game.png)

> Dữ liệu là nhân vật mẫu vẽ bằng code và nhiễu mô phỏng, chưa phải hình vẽ tay hay webcam thật.
