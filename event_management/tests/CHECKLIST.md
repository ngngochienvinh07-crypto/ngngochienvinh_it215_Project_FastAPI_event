# CHECKLIST TEST API — Event Management API

Test bằng Swagger UI (`/docs`) hoặc Postman. Mỗi dòng gồm: bước thực hiện, kết quả kỳ vọng, trạng thái.

## 1. Auth
| # | Bước test | Kỳ vọng | Kết quả |
|---|---|---|---|
| 1.1 | POST /auth/register với email/password/full_name hợp lệ | 201, trả user không có password_hash | Pass |
| 1.2 | POST /auth/register với email đã tồn tại | 400 | Pass |
| 1.3 | POST /auth/register với email sai định dạng (không có @) | 422 | Pass |
| 1.4 | POST /auth/register thiếu field bắt buộc | 422 | Pass |
| 1.5 | POST /auth/register với password < 6 ký tự | 422 | Pass |
| 1.6 | POST /auth/register với full_name rỗng/toàn khoảng trắng | 422 | Pass |
| 1.7 | POST /auth/login đúng email/password | 200, trả access_token | Pass |
| 1.8 | POST /auth/login sai password | 401 | Pass |

## 2. User
| # | Bước test | Kỳ vọng | Kết quả |
|---|---|---|---|
| 2.1 | GET /users/me không có token | 401/403 | Pass |
| 2.2 | GET /users/me với token hợp lệ | 200, không lộ password_hash | Pass |
| 2.3 | GET /users/me với token sai định dạng | 401 | Pass |
| 2.4 | GET /users/me với token hết hạn | 401 | Pass |
| 2.5 | GET /users bằng tài khoản role=USER (không phải Admin) | 403 | Pass |
| 2.6 | GET /users?search=... không có kết quả khớp | 404 kèm message | Pass |

## 3. Sự kiện
| # | Bước test | Kỳ vọng | Kết quả |
|---|---|---|---|
| 3.1 | POST /events tạo sự kiện hợp lệ | 201, tự động thành OWNER | Pass |
| 3.2 | POST /events với name rỗng/toàn khoảng trắng | 400 | Pass |
| 3.3 | GET /events (có sự kiện tham gia) | 200, chỉ trả sự kiện của mình | Pass |
| 3.4 | GET /events (chưa tham gia sự kiện nào) | 404 kèm message | Pass |
| 3.5 | GET /events/{id} là thành viên | 200 | Pass |
| 3.6 | GET /events/{id} không phải thành viên | 403 | Pass |
| 3.7 | GET /events/{id} với id không tồn tại | 404 (không phải 403) | Pass |
| 3.8 | GET /events/{id} với id không phải số (vd "abc") | 422 | Pass |
| 3.9 | PATCH /events/{id} bởi Owner | 200 | Pass |
| 3.10 | PATCH /events/{id} bởi Member (không phải Owner) | 403 | Pass |

## 4. Thành viên sự kiện
| # | Bước test | Kỳ vọng | Kết quả |
|---|---|---|---|
| 4.1 | POST /events/{id}/members bởi Owner, user hợp lệ | 201 | Pass |
| 4.2 | POST /events/{id}/members thêm trùng user đã là thành viên | 400 | Pass |
| 4.3 | POST /events/{id}/members bởi Member (không phải Owner) | 403 | Pass |
| 4.4 | GET /events/{id}/members bởi Member bất kỳ (không chỉ Owner) | 200 | Pass |
| 4.5 | GET /events/{id}/members bởi người ngoài (không phải thành viên) | 403 | Pass |
| 4.6 | DELETE /events/{id}/members/{user_id} xóa Owner duy nhất | 400, chặn xóa | Pass |
| 4.7 | DELETE /events/{id}/members/{user_id} xóa member thường | 200 | Pass |

## 5. Công việc sự kiện (Task)
| # | Bước test | Kỳ vọng | Kết quả |
|---|---|---|---|
| 5.1 | POST .../event-tasks với assignee là thành viên hợp lệ | 201 | Pass |
| 5.2 | POST .../event-tasks với assignee KHÔNG thuộc sự kiện | 400 | Pass |
| 5.3 | POST .../event-tasks với priority không hợp lệ (vd "SUPER_HIGH") | 422 | Pass |
| 5.4 | POST .../event-tasks bởi người ngoài sự kiện | 403 | Pass |
| 5.5 | GET .../event-tasks danh sách cơ bản | 200 | Pass |
| 5.6 | GET .../event-tasks filter status/priority/assignee kết hợp, có match | 200, đúng số lượng | Pass |
| 5.7 | GET .../event-tasks filter không có kết quả khớp | 404 kèm message | Pass |
| 5.8 | GET .../event-tasks sort_by=due_date&order=asc | 200, thứ tự đúng | Pass |
| 5.9 | GET .../event-tasks phân trang page vượt quá dữ liệu | 404 kèm message | Pass |
| 5.10 | GET /event-tasks/{id} bởi thành viên sự kiện | 200 | Pass |
| 5.11 | GET /event-tasks/{id} bởi người ngoài | 403 | Pass |
| 5.12 | PATCH /event-tasks/{id} cập nhật 1 field (partial update) | 200, các field khác giữ nguyên | Pass |
| 5.13 | PATCH /event-tasks/{id} với status không hợp lệ | 422 | Pass |
| 5.14 | PATCH /event-tasks/{id} bởi member không phải owner/creator/assignee | 403 | Pass |
| 5.15 | DELETE /event-tasks/{id} bởi owner/creator/assignee | 200 | Pass |
| 5.16 | DELETE /event-tasks/{id} bởi member không liên quan | 403 | Pass |

## 6. Comment & Attachment (bonus)
| # | Bước test | Kỳ vọng | Kết quả |
|---|---|---|---|
| 6.1 | POST .../comments nội dung hợp lệ | 201 | Pass |
| 6.2 | POST .../comments nội dung rỗng | 400 | Pass |
| 6.3 | GET .../comments task chưa có comment nào | 200, trả [] (bình thường, không phải lỗi) | Pass |
| 6.4 | POST .../attachments file đúng định dạng cho phép | 201 | Pass |
| 6.5 | POST .../attachments file sai định dạng (.exe) | 400 | Pass |