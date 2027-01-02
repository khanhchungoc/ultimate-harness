---
husband: <mã_chồng> # ví dụ: husband_01 (thư mục: husband-01). Mã luôn là số, không chứa tên
level: <0 | 1 | 2 | 3>
---

# Hồ sơ Đặc tả Cốt truyện - Màn <N>: <Tên Màn Chơi>

> **Thẩm quyền Tác giả**: Được thiết kế bởi `level-designer`. Là căn cứ cốt truyện pháp y (SSOT) chứa hợp đồng đối chất, bảng phân bổ ứng dụng, bảng Nodes & Edges (`CaseKnowledgeGraph`) và tiêu chí nghiệm thu kỹ thuật. Dùng đồng bộ cùng [husband-profile.md](husband-profile.md), [level-0<N>-storyboard.md](level-0<N>-storyboard.md) và [level-0<N>-phone-data.md](level-0<N>-phone-data.md). Bàn giao cho `@frontend-game-developer` để hiện thực hóa file gói cấu hình `src/data/cases/<husbandId>/level_0<N>/`.

---

## 1. Bối cảnh Vụ án & Liên kết Hồ sơ Gốc

### 1.1. Liên kết Hồ sơ Người Chồng & Người Vợ (SSOT)
- **Hồ sơ Người Chồng, Ảnh đại diện gốc, Mỏ neo Người Vợ & Nhân vật cố định**: Tái sử dụng từ [husband-profile.md](husband-profile.md) (Tuyệt đối không định nghĩa lặp lại tại đây).
- **Hành vi Khả nghi Kích hoạt Cơn Ghen Ở Màn <N>**: <ví dụ: Nửa đêm 23:45 điện thoại rung chuông nhẹ, màn hình sáng lên tin nhắn khả nghi khiến vợ lén mở máy kiểm tra>

### 1.2. Chất liệu Trào phúng & Bản chất Vụ việc
- **Nguồn cảm hứng**: <ví dụ: Tâm sự Eva, hội nhóm Vén khéo, chiêu trò chuyển khoản 1.000đ khi bị chặn tin nhắn, đặt tên bồ là Anh Tuấn Thợ Điện>
- **Bản chất Câu chuyện**: <1-2 đoạn văn giải thích rõ bản chất thực sự của vụ việc ở màn này: người chồng thực sự đang làm gì, với ai, và thủ đoạn che giấu nâng cấp thế nào so với màn trước>
- **Storyboard & Sơ đồ Dòng thời gian**: Xem chi tiết nhân khẩu học nghi phạm, kịch bản tương tác theo dòng thời gian (ai làm gì với ai, qua app nào) và sơ đồ Mermaid tại [level-0<N>-storyboard.md](level-0<N>-storyboard.md).

### 1.3. Nối tiếp Điện thoại
*Theo [quy tắc điện thoại nối tiếp](level-design-rules.md#8-điện-thoại-nối-tiếp-giữa-các-màn). Vụ án không có màn trước: ghi "bắt đầu mới" và để trống bảng.*

- **Nối từ màn nào (`previous`)**: <`level_0<N-1>` | bắt đầu mới>
- **Phần thêm**: xem [level-0<N>-phone-data.md](level-0<N>-phone-data.md). App mở thêm: <app_id | không>
- **Chứng cứ cũ dùng lại (`reusesEarlierRecord: true`)**: <nodeId | không>
- **Số dư ngân hàng**: <số dư màn trước + giao dịch mới = số dư màn này>

| Phần đổi: App / Record ID cũ | `remove` hoặc `update` | Giá trị mới | Lý do trong truyện (`reason`) |
|---|---|---|---|
| `<app_id>` / `<record_id>` | <`remove` hoặc `update`> | <giá trị mới hoặc -> | <lý do> |

---

## 2. Danh sách Nghi phạm & Danh mục Đối tượng Nhìn thấy

*Nhân khẩu học chi tiết (tuổi, giới tính, nghề nghiệp, khẩu khí và cách xưng hô chuẩn tiếng Việt với chồng) được định nghĩa tại Mục 1 của [level-0<N>-storyboard.md](level-0<N>-storyboard.md).*

| Suspect ID | Tên Hiển thị | Thân phận Thật / Nghề nghiệp | App Phát hiện Đầu tiên | Vỏ bọc Danh bạ / Biệt danh | Vai trò |
|---|---|---|---|---|---|
| `suspect_<tên_tiểu_tam>` | <ví dụ: Hương Marketing> | <ví dụ: Nữ đồng nghiệp 25 tuổi cùng cơ quan> | `internet-messaging` | <ví dụ: "Anh Tuấn Thợ Điện"> | **Kẻ chủ mưu (Culprit)** |
| `suspect_<nghi_phạm_giả>` | <ví dụ: Mai Lễ Tân> | <ví dụ: Lễ tân 24 tuổi tòa nhà văn phòng> | `ecommerce` | <ví dụ: "Mai Lễ Tân"> | Bẫy nghi ngờ (Red Herring) |
| `suspect_<người_thân>` | <ví dụ: Bé Ngọc Sinh Viên> | <ví dụ: Em gái ruột 20 tuổi của chồng> | `banking` | <ví dụ: "Bé Ngọc KTX"> | Người vô tội |

### 2.1. Danh mục Đối tượng Người chơi Nhìn thấy

| ID liên hệ / hội thoại | Loại (người / bí danh / nhóm / dịch vụ) | App | Tên nhìn thấy | Điều kiện vào bộ chọn nghi phạm / lý do loại trừ | Khóa gộp | Danh tính tác giả (không hiển thị) |
|---|---|---|---|---|---|---|
| `<contact_or_conversation_id>` | <loại> | `<app_id>` | <tên trên thẻ ghim> | <điều kiện theo hợp đồng app> | <khóa> | <ID hoặc chưa xác định> |

---

## 3. Sự thật, Lời Roasting & Thang Ngụy biện

### 3.1. Phân loại Kết luận Sự thật (Ground Truth)
- **Kết luận (`verdict`)**: `<cheating | innocent | sugar_relationship>`
- **Mã Tiểu tam (`culpritSuspectId`)**: `suspect_<tên_tiểu_tam>` (hoặc để trống `""` nếu kết luận là `innocent`)

### 3.2. Lời Roasting Kết thúc Vụ án
- **Chiến thắng Bắt ghen (`narrativeRoast`)**:
  > *"<1-2 câu châm biếm sâu cay, bóc trần toàn bộ chiêu trò của chồng và tuyên bố người vợ thắng cuộc>"*
- **Ghen Tuông Mù Quáng (`overJealousRoast`)**:
  > *"<Câu chọc quê hài hước cho từng nghi phạm vô tội khi người vợ kết tội nhầm>"*
- **Bị Giật Lại Máy (Thất bại do hết lượt nghi ngờ)**:
  > *"Bị giật lại máy! Chồng giật phắt điện thoại: 'Nửa đêm không ngủ còn mò mẫm máy anh làm gì?'"*

### 3.3. Lời chối khi đã có chứng cứ chối được (`deniedReplies`)

*Chỉ viết dòng khi `onFalse` mâu thuẫn với chứng cứ chối được đó (quy tắc: [mục 3.3 quy tắc thiết kế](level-design-rules.md#33-quy-tắc-câu-hỏi-chứng-cứ--lời-chối-confrontationscript)). Mood luôn `smug`. Game dùng dòng đầu tiên có chứng cứ đã được chứng minh. Không có dòng nào thì để bảng trống.*

| beatId | evidenceId | wifeLine | husbandLine |
|---|---|---|---|
| `beat_001` | `ev_<id>` | *"<Nhắc manh mối đã nối, chưa kết luận thêm>"* | *"<Nhận phần đã chứng minh, đổi cớ, cớ gợi ý phần còn thiếu>"* |

### 3.4. Kịch bản Đối chất Theo Nhịp (`confrontationScript`)

*Mỗi `beatId` là một câu hỏi. Số câu theo màn: xem mục 4 của quy tắc thiết kế. Cấm em-dash và en-dash trong mục này.*

#### Câu hỏi chính (`isLead: true`)

| beatId | topic | choiceId / slot | unverifiedWifeLine | unlinkedWifeLine | wifeLine | combinedWifeLine | onTrue | onFalse (thiếu thẻ) | unlinkedReply (đủ thẻ, chưa nối) |
|---|---|---|---|---|---|---|---|---|---|
| `beat_001` | <Ai?> | `choice_002` / `up` | *"<Câu hỏi sơ hở>"* | *"<Nhắc manh mối, chưa chỉ ra dây>"* | *"<Dữ kiện chung của mọi proof undeniable>"* | - | `nervous`: *"<Cớ mở đường sang câu sau>"* | `smug`: *"<Chối mặc định>"* | `nervous`: *"<Chối đúng chi tiết vừa hỏi>"* |
| `beat_002` | <Quan hệ / động cơ?> | `choice_005` / `up` | *"<...>"* | *"<...>"* | *"<...>"* | - | `nervous`: *"<...>"* | `smug`: *"<...>"* | `nervous`: *"<Chối đúng chi tiết vừa hỏi>"* |
| `beat_00K` | <Ở đâu?> | `choice_008` / `up` | *"<...>"* | *"<...>"* | *"<...>"* | *"<Bắt buộc nếu câu có ghép, nếu không thì ->"* | `broken`: *"<Nhận tội>"* | `smug`: *"<...>"* | `nervous`: *"<Chối đúng chi tiết vừa hỏi>"* |

#### Câu yếu (đúng 2 dòng mỗi `beatId`, theo quy tắc 8)

| beatId | choiceId / slot | wifeLine | onFalse |
|---|---|---|---|
| `beat_001` | `choice_003` / `left` | *"<Cùng ý, suy luận sai, chỉ bám điều đã thấy>"* | `smug`: *"<Bắt bẻ đúng chỗ suy luận sai>"* |

#### Lời thưởng (`bonusReply`, tùy chọn)

| choiceId | edgeId | wifeLine | Phản ứng của chồng |
|---|---|---|---|
| `choice_008` | `edge_<id>` | *"<Chốt thêm bằng dây à, ra thế>"* | `broken`: *"<Hết đường chối>"* |

#### Mở màn, bẫy nghi ngờ, nhầm người và kết thúc

| Bước | choiceId / slot | wifeLine | Phản ứng của chồng |
|---|---|---|---|
| `opening` (đúng 1 lựa chọn) | `choice_001` / `up` | *"{{husband.shortName}}, anh có gì giấu em không?"* | `confident`: *"<Câu chối ban đầu>"* |
| `beat_001` bẫy | `choice_003` / `left` | *"<Bẫy nghi ngờ>"* | `smug`: *"<Roast của bẫy>"* |
| nhầm người (`wrongSuspect`) | `choice_009` / `up` | *"<Hỏi chung, không nêu tên>"* | `smug`: *"<Bảo vợ nhầm người>"* |
| `ending` | `choice_010` / `left` (`divorce`) | *"<Chốt ly hôn>"* | `broken`: *"<Phản ứng cuối>"* |
| `ending` | `choice_011` / `right` (`forgive`) | *"<Chốt tha thứ>"* | `broken`: *"<Phản ứng cuối>"* |
| `epilogue` (nếu có) | - | - | <Thông báo móc nối màn sau> |

---

## 4. Cấu hình Ứng dụng & Mồi nhử Thông báo (Notification Hook)

### 4.1. Phân cấp Độ khó
- **Phân bậc Màn chơi**: Màn `<0 | 1 | 2 | 3>`
- **Số lượt nghi ngờ tối đa (`allowedStrikes`)**: `<Màn 1: 5 | Màn 2: 4 | Màn 3: 3>`
- **Số app có manh mối**: `<Màn 1: 3-4 | Màn 2: 5-6 | Màn 3: 8-11>`
- **Số câu đố mã khóa (`lockChallenges`)**: `<Màn 1: 0 | Màn 2: 1 | Màn 3: 2>`

### 4.2. Bảng Phân bổ Trạng thái Ứng dụng

| App ID | Có clue / chỉ sinh hoạt | Event / Activity ID nguồn (từ Storyboard) | Màn / trường hiện có | Khoảng trống hợp đồng nếu có |
|---|---|---|---|---|
| `<app_id>` | <vai trò> | `<EVT-XX / ACT-XX>` | <khả năng đã xác minh> | <nếu có> |

### 4.3. Thông số Thiết bị & Thông báo Mồi nhử (Zero-Spoiler Hook)
- **Đồng hồ Cốt truyện (`narrativeTime`)**: `<ví dụ: 23:45>`
- **Thời lượng Pin (`batteryPercent`)**: `<ví dụ: 42%>`
- **Nhà mạng (`carrierTag`)**: `<ví dụ: 5G>`
- **Màu Chủ đề PWA (`pwaThemeColor`)**: `<ví dụ: #0f172a>`

**Thông báo Đẩy Khởi phát (Tuyệt đối không spoil):**
- **Toast ID**: `toast_01`
- **Ứng dụng Nguồn**: `<ví dụ: internet-messaging hoặc banking>`
- **Tiêu đề Người gửi**: `<ví dụ: Tin nhắn • Vừa xong>`
- **Nội dung Rút gọn**: `"<ví dụ: Anh Tuấn Thợ Điện: 'Đồ anh để quên em cất rồi, mai em mang qua nhé.'>"`
- **Thời gian Trì hoãn**: `<ví dụ: 4 giây>`

---

## 5. Đồ Thị Bằng Chứng & Ma Trận Dữ Liệu Pháp Y

### 5.1. Liên kết Sơ đồ Mermaid (Timeline & Clue-to-Suspect Graph)
- **Sơ đồ Dòng thời gian (Story Timeline)** và **Sơ đồ Mạng lưới Manh mối - Manh mối & Manh mối - Nghi phạm (Clue & Suspect Graph)**: Xem tại Mục 3 và Mục 4 của [level-0<N>-storyboard.md](level-0<N>-storyboard.md).

### 5.2. Đồ thị và Chứng cứ (`knowledgeGraph` trong `meta.json`)
*Đồng bộ với `src/data/cases/<husbandId>/level_0<N>/meta.json`, trường `knowledgeGraph`. Mọi màn bắt buộc có. Giữ đúng tên cột: script đọc theo tên cột. Một ô không được chứa ký tự `|`.*

#### Nodes
| nodeId | type | label | App nguồn / Record ID | clueId | isInitialDisguise |
|---|---|---|---|---|---|
| `node_suspect_<id>` | `suspect` | <Tên thật & nghề> | - | - | `false` |
| `node_alias_<id>` | `alias` | <Tên ngụy trang> | `<app_id>` / `<record_id>` | `<clue_id>` | `true` |
| `node_bridge_<id>` | `bridge_id` | <SĐT / Tên TK pháp lý> | `<app_id>` / `<record_id>` | - | `false` |
| `node_record_<id>` | `record_clue` | <Bản ghi / đơn / biên lai> | `<app_id>` / `<record_id>` | `<clue_id>` | `false` |

#### Edges (chỉ dây đúng)
`relationship`: `uses_alias` / `bridges_identity` / `occurred_at` / `contradicts_alibi`.

| edgeId | beatId | sourceNodeId | targetNodeId | relationship | Nội dung nhìn thấy khớp nhau; chuẩn hóa cho phép | Ca đạt / ca không đạt | explanationRoastHint |
|---|---|---|---|---|---|---|---|
| `edge_<id>` | `beat_001` | `node_<a>` | `node_<b>` | `bridges_identity` | <giá trị và quy tắc đối chiếu, ID tin nhắn / bản ghi phải ghim> | <đầu vào và kết quả> | <tùy chọn> |

#### Evidence
*`proofs`: mỗi cụm backtick là một proof, các node trong cụm nối bằng `+` (AND); nhiều cụm là OR.*

| evidenceId | beatId | strength | proofs | unmasksSuspectId | Kết luận được phép |
|---|---|---|---|---|---|
| `ev_<id>` | `beat_001` | `undeniable` | `node_a + node_b` `node_a + node_c` | `suspect_<id>` | <mức kết luận> |
| `ev_<id>` | `beat_00K` | `deniable` | `node_d + node_e` | - | <mức kết luận> |

#### Ghép chứng cứ (`combinedEvidence`, tùy chọn)
*Hai chứng cứ `deniable`, cùng `beatId`. Không có thì để bảng trống.*

| beatId | evidenceId 1 | evidenceId 2 |
|---|---|---|

### 5.3. Thử thách Mã khóa & Câu đố (Dành cho Màn 2 & Màn 3)
*(Màn 1 để trống mục này: `lockChallenges: []`)*

| Challenge ID | Loại Đối tượng | ID Đối tượng / App | Loại Khóa | Đáp án / Mã PIN | App Chứa Manh mối | Clue ID | Câu hỏi Gợi ý (Chơi đẹp) |
|---|---|---|---|---|---|---|---|
| `lock_banking` | `app` | `banking` | `numeric_pin` | `1509` | `internet-messaging` | `CLUE-NOTE-01` | *"Nhập mã PIN 4 số của ứng dụng Ngân hàng (Gợi ý: Ngày kỷ niệm vào TechCorp)"* |

---

## 6. Lộ trình Phá án & Bảng Điều tra Nối dây

- **Đường suy luận trực quan**: Bắt đầu từ mồi nhử khởi phát `toast_01` -> giải án theo sơ đồ tại [level-0<N>-storyboard.md](level-0<N>-storyboard.md).
- **Thứ tự gợi ý Giác quan thứ 6**: Hướng dẫn thứ tự app cần kiểm tra để định hướng người chơi chơi đẹp.
- **Đặc tả bố cục Bảng Điều tra Nối dây**: Tọa độ và cơ chế hoạt động của Canvas 2A tuân thủ [US-015](../../output/epic-03-wife-notebook-verdict-social-sharing/us-015-wife-split-section-investigation-notebook-suspect-evidence-linkage-hub.md#corkboard-canvas-layout--swimlane-architecture).

---

## 7. Bàn giao Kỹ thuật cho Lead Dev Agent

### 7.1. File Cấu hình Đích
`src/data/cases/<husbandId>/level_0<N>/` gồm `meta.json` (chứa `knowledgeGraph` ở mục 5.2), `contacts.json`, `confrontation.json` (mục 3.3-3.4) và `apps/*.json`.

### 7.2. Yêu cầu Cấu trúc Mock Data & Chuẩn Gói 3 File Theo Màn (+ 1 File Hồ sơ Chồng)
- Hồ sơ gốc của người chồng (`husband-profile.md`) cùng ảnh đại diện gốc được tạo 1 lần và tái sử dụng cho mọi màn của người chồng đó.
- Mỗi màn chơi gồm **đúng 3 files**:
  1. `level-0<N>-storyboard.md`: Nhân khẩu học nghi phạm, kịch bản tương tác theo thời gian, sơ đồ Mermaid Timeline và sơ đồ Mermaid Clue-to-Clue / Clue-to-Suspect.
  2. `level-0<N>.md`: Hồ sơ đặc tả pháp y và bảng Nodes, Edges và Evidence.
  3. `level-0<N>-phone-data.md`: Kịch bản chi tiết lời thoại và bản ghi mới (chỉ phần thêm ở mục 1.3) trong khoảng thời gian D-Day $\pm$ 2-3 ngày, đảm bảo $\ge 75\%$ bản ghi sinh hoạt/giải oan. Tuyệt đối không tạo file `history.md` (dữ liệu nền quá khứ sâu do dev nạp từ shared mock fixtures).
- Toàn bộ lời thoại, tin nhắn, ghi chú, chuyển khoản tiếng Việt trong `level-0<N>-phone-data.md` phải tuân thủ đúng nhân khẩu học (tuổi tác, vai vế) và chuẩn xưng hô tiếng Việt tự nhiên (`anh/em/chị/cô/chú/con...`).

### 7.3. Tiêu chí Nghiệm thu Pháp y
1. Chạy lệnh kiểm tra hồ sơ cốt truyện:
   ```bash
   python -B .agents/skills/level-designer/scripts/sync_clues.py verify-spec ".agent-artifacts/requirements/stories/husband-<name>/level-0<N>.md"
   ```
2. Đảm bảo toàn bộ Clue IDs tồn tại trong danh mục và tuân thủ định dạng `CLUE-<APP>-XX`.
3. Kết quả [đọc duyệt ngữ nghĩa](story-first-design.md#4-đọc-duyệt-ngữ-nghĩa-trước-bàn-giao): <đường giải đã đối chiếu, tính nhất quán xưng hô tiếng Việt, phụ thuộc thay đổi, khoảng trống>.
4. Bàn giao các ca kiểm tra cho [đọc duyệt triển khai](story-first-design.md#5-đọc-duyệt-khi-triển-khai-hoặc-sửa-dữ-liệu-truyện): <ca kiểm tra / phần runtime chưa kiểm chứng>.
