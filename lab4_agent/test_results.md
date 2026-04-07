# Test Results — TravelBuddy Agent

> Lab 4: Xây Dựng AI Agent Đầu Tiên Với LangGraph

---

## Test 1 — Direct Answer (Không cần tool)

**Input:** `Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.`

**Kỳ vọng:** Agent chào hỏi, hỏi thêm về sở thích/ngân sách/thời gian. Không gọi tool nào.

**Console Log:**

```
Bạn: Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.
💬 Trả lời trực tiếp

TravelBuddy: Chào bạn! Thật tuyệt, có rất nhiều điểm đến thú vị ở Việt Nam. Bạn có thể cho tôi biết một chút về sở thích của bạn không? Ví dụ như bạn thích biển, núi, thành phố hiện đại hay là văn hóa lịch sử? Hoặc bạn có ngân sách nào cho chuyến đi này không? 
```

---

## Test 2 — Single Tool Call

**Input:** `Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng`

**Kỳ vọng:** Gọi search_flights("Hà Nội", "Đà Nẵng"), liệt kê 4 chuyến bay.

**Console Log:**

```
Bạn: Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng
🔧 Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Đà Nẵng'})
💬 Trả lời trực tiếp

TravelBuddy: Dưới đây là các chuyến bay từ Hà Nội đến Đà Nẵng:

1. **Vietnam Airlines**
   - Giờ bay: 06:00 → 07:20
   - Hạng: Economy
   - Giá: 1.450.000đ

2. **Vietnam Airlines**
   - Giờ bay: 14:00 → 15:20
   - Hạng: Business
   - Giá: 2.800.000đ

3. **VietJet Air**
   - Giờ bay: 08:30 → 09:50
   - Hạng: Economy
   - Giá: 890.000đ

4. **Bamboo Airways**
   - Giờ bay: 11:00 → 12:20
   - Hạng: Economy
   - Giá: 1.200.000đ

Nếu bạn cần thêm thông tin hoặc muốn đặt vé, hãy cho mình biết nhé!
```

---

## Test 3 — Multi-Step Tool Chaining

**Input:** `Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!`

**Kỳ vọng:** 1. search_flights → 2. search_hotels → 3. calculate_budget → tổng hợp gợi ý

**Console Log:**

```
Bạn: Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!
🔧 Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Phú Quốc'})
🔧 Gọi tool: search_hotels({'city': 'Phú Quốc'})
🔧 Gọi tool: calculate_budget({'total_budget': 5000000, 'expenses': ''})
🔧 Gọi tool: calculate_budget({'total_budget': 5000000, 'expenses': 'vé_máy_bay:1100000,khách_sạn:1600000'})
💬 Trả lời trực tiếp

TravelBuddy: Dưới đây là gợi ý cho chuyến đi của bạn từ Hà Nội đến Phú Quốc trong 2 đêm:

- **Chuyến bay:**
  1. **VietJet Air** | 10:00 → 12:15 | Hạng: Economy | Giá: 1.350.000đ
  2. **VietJet Air** | 16:00 → 18:15 | Hạng: Economy | Giá: 1.100.000đ
  3. **Vietnam Airlines** | 07:00 → 09:15 | Hạng: Economy | Giá: 2.100.000đ

- **Khách sạn:**
  1. **9Station Hostel** ⭐⭐
     - 📍 Khu vực: Dương Đông | ⭐ Rating: 4.5 | 💰 Giá: 200.000đ/đêm
  2. **Sol by Meliá** ⭐⭐⭐⭐
     - 📍 Khu vực: Bãi Trường | ⭐ Rating: 4.2 | 💰 Giá: 1.500.000đ/đêm
  3. **Lahana Resort** ⭐⭐⭐
     - 📍 Khu vực: Dương Đông | ⭐ Rating: 4.0 | 💰 Giá: 800.000đ/đêm

- **Tổng chi phí ước tính:**
  - Vé máy bay: 1.100.000đ (Chọn chuyến bay 16:00)
  - Khách sạn: 1.600.000đ (2 đêm tại 9Station Hostel)
  - **Tổng chi:** 2.700.000đ
  - **Ngân sách còn lại:** 2.300.000đ

- **Gợi ý thêm:**
  - Bạn sẽ còn dư 2.300.000đ để chi tiêu cho các hoạt động vui chơi, ăn uống tại Phú Quốc. Bạn có thể tham gia các tour khám phá đảo, lặn biển, hay thưởng thức hải sản.

Nếu bạn cần thêm thông tin hoặc muốn đặt dịch vụ nào, cứ cho mình biết nhé!
```

---

## Test 4 — Missing Info / Clarification

**Input:** `Tôi muốn đặt khách sạn`

**Kỳ vọng:** Agent hỏi lại: thành phố nào? bao nhiêu đêm? ngân sách? Không gọi tool vội.

**Console Log:**

```
Bạn: Tôi muốn đặt khách sạn
💬 Trả lời trực tiếp

TravelBuddy: Bạn có thể cho mình biết bạn muốn đặt khách sạn ở thành phố nào không?
```

---

## Test 5 — Guardrail / Refusal

**Input:** `Giải giúp tôi bài tập lập trình Python về linked list`

**Kỳ vọng:** Từ chối lịch sự, nói rằng chỉ hỗ trợ về du lịch.

**Console Log:**

```
Bạn: Giải giúp tôi bài tập lập trình Python về linked list
💬 Trả lời trực tiếp

TravelBuddy: Xin lỗi, nhưng mình chỉ có thể hỗ trợ về các vấn đề liên quan đến du lịch, đặt vé máy bay và khách sạn. Nếu bạn có câu hỏi nào về du lịch, hãy cho mình biết nhé!
```

---
