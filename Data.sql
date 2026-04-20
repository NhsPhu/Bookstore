CREATE DATABASE bookstore_pro CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- ================================================================
-- SCRIPT NẠP DỮ LIỆU MẪU "KHỔNG LỒ" CHO BOOKSTORE PRO
-- ================================================================

USE bookstore_pro;
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0; 

-- 1. XÓA SẠCH DỮ LIỆU CŨ
TRUNCATE TABLE order_details;
TRUNCATE TABLE orders;
TRUNCATE TABLE inventory_logs;
TRUNCATE TABLE import_details;
TRUNCATE TABLE import_tickets;
TRUNCATE TABLE books;
TRUNCATE TABLE customers;
TRUNCATE TABLE suppliers;
TRUNCATE TABLE categories;
TRUNCATE TABLE users;

-- 2. NẠP USERS
INSERT INTO users (username, password, fullname, role) VALUES 
('admin', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', 'Administrator', 'admin'),
('kho', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', 'Trưởng Kho', 'warehouse'),
('thungan', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', 'Thu Ngân 01', 'cashier'),
('sales', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', 'Nhân Viên Sale', 'cashier');

-- 3. NẠP DANH MỤC
INSERT INTO categories (id, name) VALUES 
(1, 'Văn học Kinh điển'),
(2, 'Tiểu thuyết Hiện đại'),
(3, 'Kinh tế & Quản trị'),
(4, 'Tâm lý & Kỹ năng sống'),
(5, 'Sách Thiếu nhi'),
(6, 'Truyện Tranh (Manga)'),
(7, 'Công nghệ & Lập trình'),
(8, 'Ngoại ngữ'),
(9, 'Lịch sử & Khoa học'),
(10, 'Sách Giáo Khoa');

-- 4. NẠP NHÀ CUNG CẤP
INSERT INTO suppliers (id, name, phone, address) VALUES 
(1, 'NXB Trẻ', '02839316289', 'TP.HCM'),
(2, 'NXB Kim Đồng', '02839303832', 'Hà Nội'),
(3, 'Nhã Nam', '02835107555', 'Hà Nội'),
(4, 'Alpha Books', '0909123456', 'Hà Nội'),
(5, 'Fahasa Trading', '1900636467', 'TP.HCM'),
(6, 'Đinh Tị Books', '0243759633', 'Hà Nội'),
(7, 'First News', '02838227979', 'TP.HCM');

-- 5. NẠP KHÁCH HÀNG (20 KHÁCH)
INSERT INTO customers (id, name, phone, email, points, tier) VALUES 
(1, 'Nguyễn Văn An', '0901000001', 'an.nguyen@gmail.com', 50, 'Normal'),
(2, 'Trần Thị Bích', '0901000002', 'bich.tran@gmail.com', 600, 'VIP'),
(3, 'Lê Văn Cường', '0901000003', 'cuong.le@yahoo.com', 120, 'Silver'),
(4, 'Phạm Thu Dung', '0901000004', 'dung.pham@outlook.com', 10, 'Normal'),
(5, 'Hoàng Văn Em', '0901000005', 'em.hoang@gmail.com', 80, 'Normal'),
(6, 'Đỗ Thị Fượng', '0901000006', 'fuong.do@gmail.com', 2000, 'VIP'),
(7, 'Ngô Văn Giang', '0901000007', 'giang.ngo@gmail.com', 300, 'Silver'),
(8, 'Vũ Thị Hoa', '0901000008', 'hoa.vu@gmail.com', 40, 'Normal'),
(9, 'Bùi Văn Hùng', '0901000009', 'hung.bui@gmail.com', 550, 'VIP'),
(10, 'Đặng Thị Lan', '0901000010', 'lan.dang@gmail.com', 0, 'Normal'),
(11, 'Hồ Văn Minh', '0901000011', 'minh.ho@gmail.com', 90, 'Normal'),
(12, 'Lý Thị Ngọc', '0901000012', 'ngoc.ly@gmail.com', 150, 'Silver'),
(13, 'Mai Văn Nam', '0901000013', 'nam.mai@gmail.com', 5, 'Normal'),
(14, 'Trương Thị Oanh', '0901000014', 'oanh.truong@gmail.com', 1100, 'VIP'),
(15, 'Võ Văn Phú', '0901000015', 'phu.vo@gmail.com', 20, 'Normal'),
(16, 'Kiều Thị Quyên', '0901000016', 'quyen.kieu@gmail.com', 70, 'Normal'),
(17, 'Dương Văn Sang', '0901000017', 'sang.duong@gmail.com', 400, 'Silver'),
(18, 'Lâm Thị Tuyết', '0901000018', 'tuyet.lam@gmail.com', 60, 'Normal'),
(19, 'Hà Văn Uy', '0901000019', 'uy.ha@gmail.com', 0, 'Normal'),
(20, 'Phan Thị Vân', '0901000020', 'van.phan@gmail.com', 30, 'Normal');

-- 6. NẠP SÁCH (50+ SÁCH)
INSERT INTO books (id, sku, isbn, title, author, category_id, supplier_id, cost_price, sell_price, stock_quantity, publish_year, page_count, weight, status) VALUES 
-- Văn học
(1, 'VH001', '978-001', 'Mắt Biếc', 'Nguyễn Nhật Ánh', 1, 1, 65000, 110000, 50, 2019, 300, 350, 'Đang kinh doanh'),
(2, 'VH002', '978-002', 'Số Đỏ', 'Vũ Trọng Phụng', 1, 3, 40000, 68000, 30, 2015, 220, 250, 'Đang kinh doanh'),
(3, 'VH003', '978-003', 'Rừng Na Uy', 'Haruki Murakami', 2, 3, 85000, 135000, 45, 2018, 500, 600, 'Đang kinh doanh'),
(4, 'VH004', '978-004', 'Nhà Giả Kim', 'Paulo Coelho', 2, 3, 45000, 79000, 120, 2020, 220, 300, 'Đang kinh doanh'),
(5, 'VH005', '978-005', 'Bố Già (The Godfather)', 'Mario Puzo', 2, 3, 90000, 155000, 40, 2017, 600, 700, 'Đang kinh doanh'),
(6, 'VH006', '978-006', 'Tắt Đèn', 'Ngô Tất Tố', 1, 3, 35000, 55000, 60, 2010, 180, 200, 'Đang kinh doanh'),
(7, 'VH007', '978-007', 'Chí Phèo', 'Nam Cao', 1, 3, 30000, 50000, 70, 2012, 150, 180, 'Đang kinh doanh'),
(8, 'VH008', '978-008', 'Ông Già Và Biển Cả', 'Hemingway', 2, 3, 40000, 65000, 40, 2016, 120, 150, 'Đang kinh doanh'),
(9, 'VH009', '978-009', 'Hoàng Tử Bé', 'Saint-Exupéry', 2, 3, 30000, 50000, 200, 2021, 96, 100, 'Đang kinh doanh'),
(10, 'VH010', '978-010', 'Những Người Khốn Khổ', 'Victor Hugo', 2, 3, 120000, 200000, 20, 2015, 1200, 1500, 'Đang kinh doanh'),

-- Kinh tế & Kỹ năng
(11, 'KT001', '978-011', 'Đắc Nhân Tâm', 'Dale Carnegie', 4, 4, 55000, 86000, 200, 2021, 320, 400, 'Đang kinh doanh'),
(12, 'KT002', '978-012', 'Cha Giàu Cha Nghèo', 'Robert Kiyosaki', 3, 4, 70000, 115000, 80, 2019, 400, 450, 'Đang kinh doanh'),
(13, 'KT003', '978-013', 'Cà Phê Cùng Tony', 'Tony Buổi Sáng', 4, 1, 50000, 85000, 100, 2018, 250, 300, 'Đang kinh doanh'),
(14, 'KT004', '978-014', 'Khởi Nghiệp Tinh Gọn', 'Eric Ries', 3, 4, 85000, 139000, 25, 2020, 350, 400, 'Đang kinh doanh'),
(15, 'KT005', '978-015', 'Tâm Lý Học Về Tiền', 'Morgan Housel', 3, 4, 95000, 169000, 60, 2022, 300, 350, 'Đang kinh doanh'),
(16, 'KT006', '978-016', 'Nhà Đầu Tư Thông Minh', 'Benjamin Graham', 3, 4, 110000, 180000, 30, 2019, 600, 700, 'Đang kinh doanh'),
(17, 'KT007', '978-017', 'Phi Lý Trí', 'Dan Ariely', 4, 4, 75000, 120000, 40, 2018, 350, 400, 'Đang kinh doanh'),
(18, 'KT008', '978-018', 'Dám Bị Ghét', 'Koga Fumitake', 4, 3, 60000, 96000, 90, 2020, 300, 350, 'Đang kinh doanh'),
(19, 'KT009', '978-019', 'Quẳng Gánh Lo Đi', 'Dale Carnegie', 4, 7, 50000, 80000, 110, 2019, 280, 300, 'Đang kinh doanh'),
(20, 'KT010', '978-020', 'Tiền Làm Chủ Cuộc Chơi', 'Tony Robbins', 3, 4, 130000, 220000, 15, 2021, 700, 900, 'Đang kinh doanh'),

-- Manga
(21, 'MG001', '978-021', 'Conan Tập 100', 'Gosho Aoyama', 6, 2, 16000, 25000, 500, 2023, 90, 120, 'Đang kinh doanh'),
(22, 'MG002', '978-022', 'Conan Tập 101', 'Gosho Aoyama', 6, 2, 16000, 25000, 450, 2023, 90, 120, 'Đang kinh doanh'),
(23, 'MG003', '978-023', 'Doraemon Tập 1', 'Fujiko F', 6, 2, 15000, 22000, 300, 2020, 180, 150, 'Đang kinh doanh'),
(24, 'MG004', '978-024', 'One Piece Tập 99', 'Oda Eiichiro', 6, 2, 18000, 28000, 250, 2022, 200, 180, 'Đang kinh doanh'),
(25, 'MG005', '978-025', 'Spy x Family Tập 1', 'Tatsuya Endo', 6, 2, 25000, 45000, 150, 2021, 210, 200, 'Đang kinh doanh'),
(26, 'MG006', '978-026', 'Thanh Gươm Diệt Quỷ 1', 'Gotoge', 6, 2, 20000, 35000, 100, 2021, 190, 190, 'Đang kinh doanh'),
(27, 'MG007', '978-027', 'Dragon Ball Super 1', 'Toriyama Akira', 6, 2, 18000, 30000, 200, 2020, 180, 180, 'Đang kinh doanh'),
(28, 'MG008', '978-028', 'Naruto Tập 1', 'Kishimoto Masashi', 6, 2, 18000, 28000, 120, 2019, 190, 180, 'Đang kinh doanh'),
(29, 'MG009', '978-029', 'Slam Dunk Deluxe 1', 'Inoue Takehiko', 6, 2, 40000, 65000, 80, 2023, 250, 300, 'Đang kinh doanh'),
(30, 'MG010', '978-030', 'Jujutsu Kaisen 1', 'Gege Akutami', 6, 2, 22000, 35000, 150, 2022, 200, 200, 'Đang kinh doanh'),

-- Công nghệ
(31, 'IT001', '978-031', 'Clean Code (Mã Sạch)', 'Robert C. Martin', 7, 5, 250000, 399000, 15, 2019, 460, 800, 'Đang kinh doanh'),
(32, 'IT002', '978-032', 'Lập trình Python cơ bản', 'Phạm Huy Hoàng', 7, 5, 80000, 145000, 40, 2023, 300, 400, 'Đang kinh doanh'),
(33, 'IT003', '978-033', 'Thuật Toán Thông Minh', 'Nhiều tác giả', 7, 5, 120000, 210000, 20, 2022, 500, 600, 'Đang kinh doanh'),
(34, 'IT004', '978-034', 'The Pragmatic Programmer', 'Andy Hunt', 7, 5, 200000, 350000, 10, 2020, 400, 500, 'Đang kinh doanh'),
(35, 'IT005', '978-035', 'Design Patterns', 'Gang of Four', 7, 5, 180000, 300000, 12, 2018, 450, 550, 'Đang kinh doanh'),

-- Thiếu nhi
(36, 'TN001', '978-036', 'Dế Mèn Phiêu Lưu Ký', 'Tô Hoài', 5, 2, 35000, 55000, 150, 2019, 140, 200, 'Đang kinh doanh'),
(37, 'TN002', '978-037', 'Chuyện Con Mèo Dạy Hải Âu Bay', 'Luis Sepúlveda', 5, 3, 40000, 65000, 80, 2017, 120, 180, 'Đang kinh doanh'),
(38, 'TN003', '978-038', 'Kính Vạn Hoa - Tập 1', 'Nguyễn Nhật Ánh', 5, 2, 50000, 85000, 60, 2015, 250, 300, 'Đang kinh doanh'),
(39, 'TN004', '978-039', 'Harry Potter và Hòn đá Phù thủy', 'J.K. Rowling', 5, 1, 120000, 180000, 50, 2021, 400, 600, 'Đang kinh doanh'),
(40, 'TN005', '978-040', 'Pippi Tất Dài', 'Astrid Lindgren', 5, 3, 45000, 70000, 55, 2018, 200, 250, 'Đang kinh doanh'),

-- Khoa học & Lịch sử
(41, 'KH001', '978-041', 'Sapiens: Lược Sử Loài Người', 'Yuval Noah Harari', 9, 4, 150000, 250000, 40, 2019, 500, 700, 'Đang kinh doanh'),
(42, 'KH002', '978-042', 'Homo Deus', 'Yuval Noah Harari', 9, 4, 160000, 260000, 35, 2020, 550, 750, 'Đang kinh doanh'),
(43, 'KH003', '978-043', 'Vũ Trụ (Cosmos)', 'Carl Sagan', 9, 3, 180000, 290000, 20, 2018, 600, 900, 'Đang kinh doanh'),
(44, 'KH004', '978-044', 'Lược Sử Thời Gian', 'Stephen Hawking', 9, 1, 80000, 130000, 30, 2017, 250, 300, 'Đang kinh doanh'),
(45, 'KH005', '978-045', 'Đại Việt Sử Ký Toàn Thư', 'Ngô Sĩ Liên', 9, 3, 300000, 500000, 10, 2015, 1000, 2000, 'Đang kinh doanh'),

-- Sách sắp hết (Test Low Stock)
(46, 'LOW01', '978-099', 'Sách Sắp Hết Hàng', 'Vô Danh', 1, 1, 50000, 100000, 3, 2010, 100, 100, 'Đang kinh doanh'),
(47, 'LOW02', '978-100', 'Sách Đã Hết', 'Vô Danh', 1, 1, 20000, 40000, 0, 2010, 100, 100, 'Đang kinh doanh'),
(48, 'LOW03', '978-101', 'Sách Còn 1 Cuốn', 'Vô Danh', 1, 1, 10000, 20000, 1, 2010, 50, 50, 'Đang kinh doanh');


-- 7. KHỞI TẠO TỒN KHO (TẠO PHIẾU NHẬP ĐẦU KỲ)
-- Bước này cực quan trọng để ứng dụng không báo lỗi thiếu hàng khi bán
INSERT INTO import_tickets (id, code, supplier_id, total_amount, note, created_date) VALUES
(1, 'IMP_SETUP_001', 1, 200000000, 'Nạp dữ liệu tồn kho ban đầu', NOW());

INSERT INTO import_details (ticket_id, book_id, quantity, import_price)
SELECT 1, id, stock_quantity, cost_price FROM books WHERE stock_quantity > 0;

INSERT INTO inventory_logs (book_id, action_type, quantity_change, current_stock, ref_code, created_date)
SELECT id, 'INIT', stock_quantity, stock_quantity, 'IMP_SETUP_001', NOW() FROM books WHERE stock_quantity > 0;

-- 8. TẠO DỮ LIỆU BÁN HÀNG LỊCH SỬ (ĐỂ VẼ BIỂU ĐỒ DOANH THU)
-- Tạo 10-15 đơn hàng rải rác trong 30 ngày qua

-- Đơn 1: Hôm nay
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(1, 'HD001', 2, 'Trần Thị Bích', 220000, 0, 220000, NOW());
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (1, 1, 2, 110000, 220000); -- Mắt Biếc x2

-- Đơn 2: Hôm qua
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(2, 'HD002', 6, 'Đỗ Thị Fượng', 500000, 50000, 450000, DATE_SUB(NOW(), INTERVAL 1 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (2, 41, 2, 250000, 500000); -- Sapiens x2

-- Đơn 3: 3 ngày trước
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(3, 'HD003', NULL, 'Khách vãng lai', 75000, 0, 75000, DATE_SUB(NOW(), INTERVAL 3 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (3, 21, 3, 25000, 75000); -- Conan x3

-- Đơn 4: 5 ngày trước
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(4, 'HD004', 3, 'Lê Văn Cường', 350000, 0, 350000, DATE_SUB(NOW(), INTERVAL 5 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (4, 31, 1, 350000, 350000); -- Clean Code

-- Đơn 5: 7 ngày trước
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(5, 'HD005', 9, 'Bùi Văn Hùng', 180000, 18000, 162000, DATE_SUB(NOW(), INTERVAL 7 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (5, 39, 1, 180000, 180000); -- Harry Potter

-- Đơn 6: 10 ngày trước
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(6, 'HD006', 14, 'Trương Thị Oanh', 500000, 0, 500000, DATE_SUB(NOW(), INTERVAL 10 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (6, 45, 1, 500000, 500000); -- Đại Việt Sử Ký

-- Đơn 7: 15 ngày trước (Đơn lớn)
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(7, 'HD007', 2, 'Trần Thị Bích', 1200000, 100000, 1100000, DATE_SUB(NOW(), INTERVAL 15 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES 
(7, 11, 5, 86000, 430000), -- Đắc Nhân Tâm x5
(7, 12, 5, 115000, 575000), -- Cha Giàu x5
(7, 13, 2, 85000, 170000); -- Cà phê Tony x2

-- Đơn 8: 20 ngày trước
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(8, 'HD008', NULL, 'Khách vãng lai', 45000, 0, 45000, DATE_SUB(NOW(), INTERVAL 20 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (8, 25, 1, 45000, 45000); -- Spy x Family

-- Đơn 9: 25 ngày trước
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(9, 'HD009', 1, 'Nguyễn Văn An', 135000, 0, 135000, DATE_SUB(NOW(), INTERVAL 25 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (9, 3, 1, 135000, 135000); -- Rừng Na Uy

-- Đơn 10: 28 ngày trước
INSERT INTO orders (id, code, customer_id, customer_name, total_amount, discount, final_amount, created_date) VALUES
(10, 'HD010', 5, 'Hoàng Văn Em', 68000, 0, 68000, DATE_SUB(NOW(), INTERVAL 28 DAY));
INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (10, 2, 1, 68000, 68000); -- Số Đỏ

-- CẬP NHẬT LOG KHO CHO CÁC ĐƠN HÀNG VỪA TẠO
-- (Trong thực tế ứng dụng sẽ tự làm, nhưng ở đây ta chạy script nên phải chèn thủ công để dữ liệu khớp)
INSERT INTO inventory_logs (book_id, action_type, quantity_change, current_stock, ref_code, created_date)
SELECT book_id, 'EXPORT_SALE', -quantity, 10, concat('HD_AUTO_', id), NOW() FROM order_details;

SET FOREIGN_KEY_CHECKS = 1; 
-- HOÀN TẤT