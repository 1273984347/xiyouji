# stats 反向索引（W704 建·与 file-index 同构的第二实体索引）

> 由 `python scripts/stats.py` 自动生成·禁手改；变更史=scripts/output/stats-changelog.json。
> 正向：给定 stats key 查口径与来路；反向：给定 W 号查它变更了哪些数字。

## 正向：stats key 实体卡

> **字段语义（W716 注）**：`introduced_by`=口径首次**正式化**批次（非历史首次出现批次）；`last_changed_by`=stats.py **检出**值变更的最近批次（建账前变更不记，如 site/reader 621→622 系主题枢纽页批次新增、早于建账）；`generator` 恒为 `scripts/stats.py` 故省略列。

| key | value | domain | introduced_by | last_changed_by |
|---|---|---|---|---|
| a1_a6_docs | 632 | docs/01-06 六板块顶层内容 .md（排除 README） | W505 | 1477 |
| a2_docs | 44 | docs/06-个人随笔/*.md（排除 README） | W904 | W904 |
| a3_docs | 215 | docs/02-人物深度分析/*.md（排除 README） | W904 | W904 |
| a4_docs | 210 | docs/03-主题与情节专题/*.md（排除 README） | W722 | 1477 |
| a5_docs | 44 | docs/04-文化与历史背景/*.md（排除 README） | W904 | W1476 |
| a6_docs | 19 | docs/05-诗词歌赋/*.md（排除 README） | W904 | W1243 |
| cognition_docs | 3 | docs/08-提升认知/*.md（排除 README） | W904 | W1096 |
| csp_covered | 881 | html_total − _template.html（generate_csp TEMPLATE_EXCLUDE） | W459 | W1554 |
| gate_count | 89 | scripts/verify_delivery.py「第 N 槽/门禁」max | W493 | 1573 |
| html_total | 882 | site/**/*.html（递归全站） | W459 | W1554 |
| icon_allowlist_entries | 63 | scripts/output/_w0949_icon_field_allowlist.json 顶层数组长度 | W1053 | W1261 |
| inline_css_pages | 641 | site 全树含 INLINED 标记页 | W459 | W1477 |
| learn_docs | 4 | docs/07-学以致用/*.md（排除 README） | W904 | W1096 |
| methodology_docs | 30 | docs/10-方法论沉淀/*.md（含索引 README） | W070 | 1445 |
| pitfalls_cascade | 33 | pitfalls.md 主题「级联 / CHANGELOG」实测条目数 | W1215 | W1546 |
| pitfalls_css | 91 | pitfalls.md 主题「CSS / 视觉渲染」实测条目数 | W1215 | W1299 |
| pitfalls_data | 29 | pitfalls.md 主题「数据 / 内容可信度」实测条目数 | W1215 | W1546 |
| pitfalls_flow | 237 | pitfalls.md 主题「流程 / 协作 / 取证」实测条目数 | W1215 | 1597 |
| pitfalls_git | 46 | pitfalls.md 主题「git / 提交 / 并发」实测条目数 | W1215 | W1596 |
| pitfalls_js | 14 | pitfalls.md 主题「JS / CSP / 运行时」实测条目数 | W1215 | W1333 |
| pitfalls_total | 450 | pitfalls.md 六主题实测条目之和（E-NN 本体口径） | W1215 | 1597 |
| pytest_collected | 2814 | pytest --collect-only -q 收集数（tests/e2e 浏览器套件按 pytest.ini addopts 排除·W401 决议） | W830 | 1597 |
| report_docs | 19 | docs/11-方案报告/**/*.md（含索引 README·W757 目录改名与子目录化） | W737 | 1586 |
| scan_files | 880 | html_total − _template.html − _shell.html（check_js_syntax/check_structure） | W459 | W1554 |
| script_classes | 34 | scripts/[A-Z]_* 类目录数 | W528 | W528 |
| seo_scanned | 880 | html_total − 两模板壳（check_seo_head SEO_EXCLUDE） | W591 | W1554 |
| site_data_html | 91 | site/data/*.html | W459 | W1554 |
| site_en_html | 138 | site/en/*.html | W528 | W528 |
| site_reader_html | 639 | site/reader/**/*.html | W593 | W1477 |
| site_root_html | 10 | site/*.html | W459 | W1141 |
| spirit_docs | 4 | docs/09-精神塑造/*.md（排除 README） | W904 | W1096 |
| visualization_pages | 90 | site/data_html − _shell.html | W459 | W1554 |
| w864_entries | 0 | scripts/output/_w0864_accent_exemptions.json batches[].exemptions 条目合计 | W1053 | 1291 |

## 反向：W → stats key 变更（新→旧）

### 1597（2027-01-02 00:53:24）
- pitfalls_flow: 236 → 237
- pitfalls_total: 449 → 450
- pytest_collected: 2813 → 2814

### W1596（2027-01-01 23:19:06）
- pitfalls_flow: 235 → 236
- pitfalls_total: 448 → 449
- pytest_collected: 2810 → 2813

### W1596（2027-01-01 23:08:51）
- pytest_collected: 2809 → 2810

### W1596（2027-01-01 22:51:24）
- pitfalls_git: 45 → 46
- pitfalls_total: 447 → 448
- pytest_collected: 2807 → 2809

### W1596（2027-01-01 22:43:24）
- pitfalls_flow: 234 → 235
- pitfalls_total: 446 → 447
- pytest_collected: 2796 → 2807

### W1596（2027-01-01 22:19:58）
- pitfalls_git: 44 → 45
- pitfalls_total: 445 → 446
- pytest_collected: 2789 → 2796

### 1596（2027-01-01 22:09:55）
- pytest_collected: 2772 → 2789

### 1595（2027-01-01 20:09:48）
- pytest_collected: 2769 → 2772

### 1595（2027-01-01 20:03:30）
- pytest_collected: 2768 → 2769

### 1595（2027-01-01 19:55:15）
- pitfalls_flow: 233 → 234
- pitfalls_total: 444 → 445
- pytest_collected: 2755 → 2768

### 1594（2027-01-01 10:01:25）
- pytest_collected: 2745 → 2755

### W1593（2027-01-01 01:37:33）
- pytest_collected: 2743 → 2745

### 1593（2027-01-01 01:10:15）
- pytest_collected: 2728 → 2743

### 1592（2027-01-01 00:25:16）
- pytest_collected: 2723 → 2728

### 1591（2026-12-31 23:51:21）
- pytest_collected: 2715 → 2723

### 1590（2026-12-31 23:17:13）
- pytest_collected: 2703 → 2715

### 1589（2026-12-31 22:37:18）
- pytest_collected: 2691 → 2703

### 1586（2026-12-30 04:07:57）
- report_docs: 18 → 19

### 1585（2026-12-30 03:40:43）
- pytest_collected: 2685 → 2691

### 1585（2026-12-30 03:04:30）
- pytest_collected: 2668 → 2685

### 1584（2026-12-30 02:31:57）
- report_docs: 17 → 18

### W1583（2026-12-30 02:22:06）
- report_docs: 16 → 17

### 1583（2026-12-30 01:56:10）
- pytest_collected: 2667 → 2668

### 1583（2026-12-30 01:49:41）
- pytest_collected: 2651 → 2667

### 1576（2026-12-29 04:27:46）
- report_docs: 15 → 16

### 1573（2026-12-29 02:56:40）
- gate_count: 88 → 89
- pytest_collected: 2650 → 2651

### 1572（2026-12-29 02:30:08）
- report_docs: 3 → 15

### 1569（2026-12-29 01:36:14）
- pytest_collected: 2647 → 2650

### 1569（2026-12-29 01:07:09）
- pytest_collected: 2646 → 2647

### 1568（2026-12-29 00:20:27）
- report_docs: 2 → 3

### 1560（2026-12-28 22:18:17）
- report_docs: 1 → 2

### 1557（2026-12-28 09:42:31）
- gate_count: 86 → 88
- pytest_collected: 2635 → 2646

### 1556（2026-12-28 09:03:11）
- report_docs: 0 → 1

### （未记 W）（2026-12-28 09:01:23）
- pytest_collected: 2632 → 2635

### W1554（2026-12-28 07:06:40）
- pytest_collected: 2631 → 2632

### 1554（2026-12-28 06:43:57）
- pytest_collected: 2615 → 2631

### W1554（2026-12-28 06:28:45）
- csp_covered: 877 → 881
- html_total: 878 → 882
- scan_files: 876 → 880
- seo_scanned: 876 → 880

### W1554（2026-12-28 06:27:48）
- csp_covered: 881 → 877
- html_total: 882 → 878
- pytest_collected: 2614 → 2615
- scan_files: 880 → 876
- seo_scanned: 880 → 876
- site_data_html: 95 → 91
- visualization_pages: 94 → 90

### W1554（2026-12-28 06:16:04）
- csp_covered: 877 → 881
- html_total: 878 → 882
- scan_files: 876 → 880
- seo_scanned: 876 → 880
- site_data_html: 91 → 95
- visualization_pages: 90 → 94

### W1554（2026-12-28 06:09:26）
- pytest_collected: 2607 → 2614

### W1554（2026-12-28 06:05:59）
- pytest_collected: 2603 → 2607

### W1553（2026-12-28 05:16:07）
- pytest_collected: 2602 → 2603

### 1553（2026-12-28 05:09:14）
- pytest_collected: 2583 → 2602

### W1552（2026-12-28 04:18:16）
- pytest_collected: 2581 → 2583

### （未记 W）（2026-12-27 15:55:48）
- pytest_collected: 2579 → 2581

### W1551（2026-12-27 22:45:59）
- pytest_collected: 2578 → 2579

### 1548（2026-12-26 22:52:56）
- pytest_collected: 2572 → 2578

### W1548（2026-12-26 21:57:52）
- gate_count: 85 → 86
- pytest_collected: 2553 → 2572

### W1546（2026-12-26 20:24:19）
- pitfalls_cascade: 31 → 33
- pitfalls_data: 28 → 29
- pitfalls_flow: 232 → 233
- pitfalls_total: 440 → 444

### W1544（2026-12-26 07:06:26）
- pytest_collected: 2552 → 2553

### W1544（2026-12-26 06:36:23）
- pytest_collected: 2560 → 2552

### W1542（2026-12-26 06:02:01）
- report_docs: 284 → 0

### W1537（2026-12-26 03:56:28）
- pytest_collected: 2557 → 2560

### 1536（2026-12-26 03:36:42）
- pytest_collected: 2552 → 2557

### W1533（2026-12-25 23:44:03）
- report_docs: 280 → 284

### 1532（2026-12-24 20:35:21）
- pytest_collected: 2543 → 2552

### 1531（2026-12-24 19:46:01）
- pytest_collected: 2533 → 2543

### 1530（2026-12-24 02:01:09）
- pitfalls_git: 43 → 44
- pitfalls_total: 439 → 440
- pytest_collected: 2529 → 2533

### 1530（2026-12-23 07:01:23）
- pitfalls_flow: 231 → 232
- pitfalls_total: 438 → 439
- pytest_collected: 2510 → 2529

### 1528（2026-12-23 03:04:53）
- report_docs: 279 → 280

### W1526（2026-12-22 23:26:29）
- pitfalls_flow: 230 → 231
- pitfalls_total: 437 → 438

### W1525（2026-12-22 06:41:29）
- pytest_collected: 2504 → 2510

### 1522（2026-12-22 01:43:45）
- pytest_collected: 2505 → 2504

### 1521（2026-12-22 00:12:17）
- pytest_collected: 2520 → 2505

### 1521（2026-12-21 22:49:39）
- pytest_collected: 2567 → 2520

### 1520（2026-12-20 03:13:04）
- pytest_collected: 2568 → 2567

### 1519（2026-12-20 01:27:25）
- pytest_collected: 2563 → 2568

### 1518（2026-12-20 00:58:31）
- pytest_collected: 2562 → 2563

### 1518（2026-12-20 00:36:47）
- gate_count: 84 → 85
- pytest_collected: 2557 → 2562

### 1517（2026-12-20 00:01:41）
- pytest_collected: 2550 → 2557

### 1516（2026-12-19 21:57:25）
- pytest_collected: 2544 → 2550

### 1515（2026-12-19 21:15:56）
- report_docs: 278 → 279

### 1514（2026-12-19 19:46:05）
- pytest_collected: 2543 → 2544

### 1514（2026-12-19 19:11:04）
- pytest_collected: 2537 → 2543

### 1513（2026-12-19 18:30:20）
- pytest_collected: 2536 → 2537

### 1512（2026-12-19 17:57:48）
- pytest_collected: 2535 → 2536

### 1512（2026-12-19 16:55:38）
- pytest_collected: 2534 → 2535

### 1511（2026-12-19 09:11:20）
- pytest_collected: 2529 → 2534

### 1508（2026-12-19 01:00:03）
- pytest_collected: 2508 → 2529

### 1506（2026-12-18 20:16:16）
- pytest_collected: 2507 → 2508

### W1505（2026-12-18 10:58:41）
- pytest_collected: 2502 → 2507

### 1505（2026-12-18 10:45:49）
- pytest_collected: 2501 → 2502
- report_docs: 277 → 278

### （未记 W）（2026-12-18 10:06:44）
- pitfalls_flow: 229 → 230
- pitfalls_git: 42 → 43
- pitfalls_total: 435 → 437

### W1497（2026-12-18 02:02:58）
- pytest_collected: 2498 → 2501

### 1495（2026-12-17 23:36:08）
- pytest_collected: 2494 → 2498

### 1494（2026-12-17 23:04:06）
- pytest_collected: 2486 → 2494

### W1493（2026-12-17 22:25:02）
- pytest_collected: 2485 → 2486

### 1492（2026-12-17 21:40:44）
- pytest_collected: 2479 → 2485

### 1489（2026-12-17 18:51:54）
- pytest_collected: 2468 → 2479

### 1488（2026-12-17 05:20:43）
- pytest_collected: 2433 → 2468

### 1486（2026-12-17 03:22:32）
- pytest_collected: 2428 → 2433

### 1485（2026-12-17 02:12:19）
- pytest_collected: 2408 → 2428

### 1484（2026-12-17 01:02:39）
- pytest_collected: 2377 → 2408

### 1483（2026-12-16 05:55:22）
- pytest_collected: 2374 → 2377

### 1480（2026-12-16 01:07:55）
- pytest_collected: 2370 → 2374

### 1480（2026-12-16 00:46:14）
- pytest_collected: 2368 → 2370

### 1480（2026-12-16 00:41:15）
- pytest_collected: 2360 → 2368
- report_docs: 276 → 277

### W1477（2026-12-15 05:58:54）
- csp_covered: 876 → 877
- html_total: 877 → 878
- inline_css_pages: 640 → 641
- scan_files: 875 → 876
- seo_scanned: 875 → 876
- site_reader_html: 638 → 639

### 1477（2026-12-15 04:42:08）
- a1_a6_docs: 631 → 632
- a4_docs: 209 → 210

### 1476（2026-12-15 03:06:28）
- csp_covered: 875 → 876
- html_total: 876 → 877
- inline_css_pages: 639 → 640
- scan_files: 874 → 875
- seo_scanned: 874 → 875
- site_reader_html: 637 → 638

### W1476（2026-12-15 03:00:29）
- a1_a6_docs: 630 → 631
- a5_docs: 43 → 44

### 1475（2026-12-15 01:33:22）
- pytest_collected: 2359 → 2360

### 1474（2026-12-15 00:32:36）
- pytest_collected: 2354 → 2359

### W1473（2026-12-14 23:42:32）
- csp_covered: 874 → 875
- html_total: 875 → 876
- inline_css_pages: 638 → 639
- scan_files: 873 → 874
- seo_scanned: 873 → 874
- site_reader_html: 636 → 637

### （未记 W）（2026-12-14 21:09:25）
- a1_a6_docs: 629 → 630
- a5_docs: 42 → 43

### 1472（2026-12-14 03:36:43）
- pytest_collected: 2349 → 2354

### 1471（2026-12-13 23:41:05）
- report_docs: 275 → 276

### 1470（2026-12-13 20:46:27）
- report_docs: 273 → 275

### 1469（2026-12-13 18:55:23）
- pytest_collected: 2344 → 2349

### 1468（2026-12-13 08:26:22）
- pytest_collected: 2341 → 2344

### 1466（2026-12-13 05:27:09）
- pytest_collected: 2338 → 2341

### 1465（2026-12-13 04:45:13）
- pytest_collected: 2334 → 2338

### 1464（2026-12-13 04:09:59）
- pytest_collected: 2331 → 2334

### 1463（2026-12-13 03:25:56）
- pitfalls_cascade: 30 → 31
- pitfalls_total: 434 → 435
- pytest_collected: 2328 → 2331
- report_docs: 272 → 273

### 1462（2026-12-12 07:12:24）
- pytest_collected: 2325 → 2328

### 1461（2026-12-12 06:34:24）
- pytest_collected: 2321 → 2325

### 1460（2026-12-12 06:07:26）
- pytest_collected: 2317 → 2321
- report_docs: 271 → 272

### 1459（2026-12-12 05:39:44）
- report_docs: 270 → 271

### 1458（2026-12-12 05:01:05）
- report_docs: 269 → 270

### 1457（2026-12-11 21:27:08）
- pytest_collected: 2307 → 2317

### 1456（2026-12-11 20:35:35）
- pytest_collected: 2298 → 2307

### 1455（2026-12-11 19:39:10）
- pytest_collected: 2291 → 2298

### 1454（2026-12-11 19:08:54）
- pytest_collected: 2285 → 2291

### 1453（2026-12-11 01:55:44）
- pytest_collected: 2275 → 2285

### 1451（2026-12-10 21:59:58）
- pytest_collected: 2273 → 2275

### （未记 W）（2026-12-10 21:58:11）
- pytest_collected: 2260 → 2273

### 1450（2026-12-10 20:28:41）
- pytest_collected: 2253 → 2260

### 1449（2026-12-10 18:56:59）
- pytest_collected: 2238 → 2253

### 1448（2026-12-10 00:54:19）
- pytest_collected: 2236 → 2238

### 1448（2026-12-10 00:39:35）
- pytest_collected: 2230 → 2236

### 1447（2026-12-09 21:06:57）
- pytest_collected: 2220 → 2230

### 1445（2026-12-09 08:42:12）
- methodology_docs: 29 → 30
- report_docs: 268 → 269

### 1441（2026-12-08 19:39:00）
- report_docs: 267 → 268

### 1436（2026-12-08 03:57:03）
- pytest_collected: 2219 → 2220

### 1436（2026-12-08 03:42:40）
- pytest_collected: 2215 → 2219

### 1435（2026-12-08 02:41:41）
- pytest_collected: 2209 → 2215

### 1434（2026-12-08 01:42:21）
- pytest_collected: 2204 → 2209

### 1433（2026-12-08 00:28:02）
- pytest_collected: 2203 → 2204
- report_docs: 266 → 267

### 1432（2026-12-07 23:07:04）
- pytest_collected: 2197 → 2203

### 1431（2026-12-07 21:31:08）
- pytest_collected: 2196 → 2197

### 1430（2026-12-07 20:58:38）
- pytest_collected: 2195 → 2196

### W1429（2026-12-07 20:40:39）
- pytest_collected: 2193 → 2195

### 1428（2026-12-07 19:57:54）
- pytest_collected: 2174 → 2193

### 1423（2026-12-07 06:04:31）
- pytest_collected: 2171 → 2174

### W1417（2026-12-07 00:23:19）
- pytest_collected: 2168 → 2171

### 1413（2026-12-06 20:15:19）
- report_docs: 265 → 266

### 1410（2026-12-04 05:48:29）
- pytest_collected: 2165 → 2168

### 1409（2026-12-04 04:36:01）
- pytest_collected: 2162 → 2165

### 1408（2026-12-04 03:41:37）
- pytest_collected: 2161 → 2162

### 1408（2026-12-04 03:08:16）
- pytest_collected: 2158 → 2161

### 1407（2026-12-04 02:17:48）
- pytest_collected: 2155 → 2158

### 1406（2026-12-04 01:33:47）
- pytest_collected: 2154 → 2155

### 1406（2026-12-04 00:57:15）
- pytest_collected: 2148 → 2154

### W1403（2026-12-03 08:30:06）
- pytest_collected: 2147 → 2148

### W1403（2026-12-03 08:25:44）
- pytest_collected: 2146 → 2147

### W1403（2026-12-03 07:30:33）
- pytest_collected: 2139 → 2146

### W1402（2026-12-03 06:58:16）
- pitfalls_flow: 228 → 229
- pitfalls_total: 433 → 434

### W1401（2026-12-03 06:34:20）
- pytest_collected: 2138 → 2139

### W1401（2026-12-03 05:52:26）
- pitfalls_flow: 227 → 228
- pitfalls_git: 41 → 42
- pitfalls_total: 431 → 433

### W1400（2026-12-03 03:16:31）
- pytest_collected: 2135 → 2138

### W1400（2026-12-03 02:57:38）
- pytest_collected: 2134 → 2135

### W1399（2026-12-03 02:12:55）
- pitfalls_flow: 226 → 227
- pitfalls_total: 430 → 431

### W1398（2026-12-03 00:25:05）
- pytest_collected: 2125 → 2134

### W1397（2026-12-02 22:24:43）
- pytest_collected: 2115 → 2125

### W1396（2026-12-02 21:32:24）
- pytest_collected: 2099 → 2115

### 1396（2026-12-02 09:03:52）
- pytest_collected: 2099 → 2115

### 1392（2026-12-02 04:51:10）
- pytest_collected: 2096 → 2099

### 1391（2026-12-02 03:09:44）
- pytest_collected: 2095 → 2096

### 1391（2026-12-02 02:24:46）
- pytest_collected: 2081 → 2095

### 1389（2026-12-01 23:27:08）
- pytest_collected: 2078 → 2081

### 1385（2026-12-01 11:18:10）
- pytest_collected: 2077 → 2078

### 1385（2026-12-01 10:48:09）
- pitfalls_flow: 225 → 226
- pitfalls_total: 429 → 430
- pytest_collected: 2068 → 2077

### 1384（2026-12-01 08:52:46）
- pytest_collected: 2064 → 2068

### 1383（2026-12-01 08:18:36）
- pytest_collected: 2059 → 2064

### 1382（2026-12-01 07:50:21）
- pytest_collected: 2058 → 2059

### 1381（2026-12-01 07:31:53）
- pytest_collected: 2057 → 2058

### 1380（2026-12-01 05:54:26）
- pytest_collected: 2055 → 2057

### 1378（2026-12-01 04:50:08）
- pytest_collected: 2054 → 2055

### 1376（2026-12-01 03:59:43）
- pytest_collected: 2050 → 2054

### 1375（2026-12-01 03:30:27）
- pytest_collected: 2046 → 2050

### 1373（2026-12-01 02:34:53）
- pytest_collected: 2041 → 2046

### 1372（2026-12-01 02:05:27）
- pytest_collected: 2032 → 2041

### 1369（2026-12-01 00:25:05）
- pytest_collected: 2025 → 2032

### 1368（2026-11-30 01:28:59）
- pytest_collected: 2013 → 2025

### 1367（2026-11-29 23:20:02）
- pytest_collected: 2007 → 2013

### W1366（2026-11-29 21:34:28）
- pytest_collected: 1997 → 2007

### 1365（2026-11-29 02:47:07）
- pytest_collected: 1996 → 1997

### 1365（2026-11-28 22:21:05）
- pytest_collected: 1981 → 1996

### 1360（2026-11-28 18:50:36）
- report_docs: 264 → 265

### 1359（2026-11-28 12:51:34）
- report_docs: 263 → 264

### W1354（2026-11-28 11:50:49）
- report_docs: 262 → 263

### 1350（2026-11-28 07:59:52）
- pytest_collected: 1980 → 1981

### 1349（2026-11-28 06:36:27）
- pytest_collected: 1978 → 1980

### 1348（2026-11-28 05:48:17）
- pytest_collected: 1975 → 1978

### W1342（2026-11-28 01:08:03）
- pytest_collected: 1968 → 1975
- report_docs: 261 → 262

### 1340（2026-11-27 23:40:15）
- pytest_collected: 1958 → 1968

### W1338（2026-11-27 07:00:36）
- report_docs: 260 → 261

### W1337（2026-11-27 06:06:32）
- methodology_docs: 28 → 29

### W1336（2026-11-27 05:39:36）
- gate_count: 83 → 84
- pytest_collected: 1957 → 1958

### W1335（2026-11-27 05:24:53）
- pytest_collected: 1956 → 1957

### W1335（2026-11-27 04:59:10）
- pytest_collected: 1949 → 1956

### W1334（2026-11-27 04:16:55）
- report_docs: 259 → 260

### W1333（2026-11-27 01:59:00）
- pitfalls_flow: 224 → 225
- pitfalls_total: 428 → 429

### W1333（2026-11-27 00:17:12）
- pitfalls_js: 13 → 14
- pitfalls_total: 427 → 428
- pytest_collected: 1947 → 1949

### W1333（2026-11-26 23:41:26）
- report_docs: 258 → 259

### 1333（2026-11-26 23:40:44）
- inline_css_pages: 637 → 638
- pytest_collected: 1940 → 1947

### W1332（2026-11-26 22:51:24）
- pytest_collected: 1938 → 1940

### W1332（2026-11-26 22:05:11）
- report_docs: 257 → 258

### 1332（2026-11-26 22:04:18）
- pytest_collected: 1930 → 1938

### W1331（2026-11-26 19:15:42）
- report_docs: 256 → 257

### 1331（2026-11-26 19:10:19）
- pytest_collected: 1922 → 1930

### 1330（2026-11-26 04:30:46）
- pytest_collected: 1914 → 1922

### 1328（2026-11-26 01:31:59）
- pytest_collected: 1912 → 1914

### 1327（2026-11-25 23:45:11）
- pytest_collected: 1904 → 1912

### W1326（2026-11-25 22:39:43）
- pitfalls_git: 40 → 41
- pitfalls_total: 426 → 427

### W1325（2026-11-25 21:52:55）
- report_docs: 255 → 256

### 1322（2026-11-25 19:27:17）
- pytest_collected: 1902 → 1904

### 1322（2026-11-25 19:25:57）
- pytest_collected: 1897 → 1902

### 1321（2026-11-25 18:54:16）
- pytest_collected: 1895 → 1897

### 1318（2026-11-25 06:38:24）
- pytest_collected: 1894 → 1895

### 1317（2026-11-25 02:50:33）
- pytest_collected: 1893 → 1894

### W1316（2026-11-25 00:50:53）
- pytest_collected: 1887 → 1893

### 1314（2026-11-24 07:26:08）
- pytest_collected: 1880 → 1887

### 1313（2026-11-24 06:47:44）
- pytest_collected: 1877 → 1880

### 1312（2026-11-24 06:04:25）
- pytest_collected: 1859 → 1877

### W1311（2026-11-24 03:02:40）
- report_docs: 254 → 255

### W1310（2026-11-24 01:15:54）
- report_docs: 253 → 254

### W1309（2026-11-23 22:20:12）
- report_docs: 252 → 253

### 1309（2026-11-23 22:19:33）
- pytest_collected: 1858 → 1859

### 1309（2026-11-23 22:15:25）
- pitfalls_cascade: 26 → 30
- pitfalls_git: 39 → 40
- pitfalls_total: 421 → 426

### 1308（2026-11-23 21:14:03）
- pytest_collected: 1855 → 1858

### 1308（2026-11-23 20:52:46）
- pytest_collected: 1852 → 1855

### 1308（2026-11-23 20:23:24）
- pytest_collected: 1849 → 1852

### 1308（2026-11-23 20:12:19）
- report_docs: 251 → 252

### 1308（2026-11-23 20:11:11）
- pytest_collected: 1844 → 1849

### 1308（2026-11-23 20:02:04）
- pytest_collected: 1836 → 1844

### W1307（2026-11-23 18:26:22）
- report_docs: 250 → 251

### W1306（2026-11-23 00:26:09）
- pytest_collected: 1831 → 1836

### W1301（2026-11-22 21:30:11）
- report_docs: 249 → 250

### W1302（2026-11-22 20:07:07）
- report_docs: 250 → 249

### W1302（2026-11-22 19:27:59）
- csp_covered: 875 → 874
- html_total: 876 → 875
- scan_files: 874 → 873
- seo_scanned: 874 → 873
- site_data_html: 92 → 91
- visualization_pages: 91 → 90

### W1302（2026-11-22 19:22:18）
- report_docs: 249 → 250

### W1302（2026-11-22 19:20:26）
- csp_covered: 874 → 875
- html_total: 875 → 876
- scan_files: 873 → 874
- seo_scanned: 873 → 874
- site_data_html: 91 → 92
- visualization_pages: 90 → 91

### W1301（2026-11-22 19:04:20）
- report_docs: 248 → 249

### W1300（2026-11-22 18:16:59）
- report_docs: 247 → 248

### W1299（2026-11-22 16:52:53）
- report_docs: 246 → 247

### 1299（2026-11-22 16:52:39）
- pytest_collected: 1828 → 1831

### W1299（2026-11-22 16:49:28）
- pitfalls_css: 90 → 91
- pitfalls_total: 420 → 421

### W1298（2026-11-22 05:50:22）
- report_docs: 245 → 246

### 1298（2026-11-22 05:50:12）
- pytest_collected: 1827 → 1828

### W1297（2026-11-22 05:11:20）
- report_docs: 244 → 245

### W1296（2026-11-22 04:56:52）
- report_docs: 243 → 244

### W1295（2026-11-22 04:42:47）
- report_docs: 242 → 243

### W1294（2026-11-22 04:19:26）
- report_docs: 241 → 242

### W1293（2026-11-22 03:31:10）
- report_docs: 240 → 241

### W1292（2026-11-22 02:11:56）
- report_docs: 239 → 240

### 1292（2026-11-22 02:11:44）
- pytest_collected: 1824 → 1827

### W1291（2026-11-21 23:59:58）
- report_docs: 237 → 239

### 1291（2026-11-21 23:57:09）
- w864_entries: 259 → 0

### W1291（2026-11-21 23:49:25）
- pitfalls_flow: 223 → 224
- pitfalls_total: 419 → 420

### W1290（2026-11-21 22:44:24）
- report_docs: 236 → 237

### W1290（2026-11-21 22:39:56）
- pytest_collected: 1811 → 1824

### W1289（2026-11-21 21:51:20）
- report_docs: 235 → 236

### 1289（2026-11-21 21:26:25）
- pytest_collected: 1804 → 1811

### 1288（2026-11-21 19:36:15）
- report_docs: 234 → 235

### W1288（2026-11-21 19:32:27）
- pitfalls_flow: 220 → 223
- pitfalls_total: 416 → 419

### 1287（2026-11-21 17:55:04）
- pitfalls_data: 27 → 28
- pitfalls_total: 415 → 416
- report_docs: 233 → 234

### W1286（2026-11-21 08:43:28）
- pitfalls_data: 26 → 27
- pitfalls_total: 414 → 415

### W1286（2026-11-21 08:00:24）
- pitfalls_data: 25 → 26
- pitfalls_total: 413 → 414

### W1286（2026-11-21 07:54:53）
- pitfalls_data: 24 → 25
- pitfalls_total: 412 → 413

### W1286（2026-11-21 07:04:30）
- pitfalls_data: 23 → 24
- pitfalls_total: 411 → 412

### W1286（2026-11-21 06:09:49）
- pitfalls_cascade: None → 26
- pitfalls_css: None → 90
- pitfalls_data: None → 23
- pitfalls_flow: None → 220
- pitfalls_git: None → 39
- pitfalls_js: None → 13
- pitfalls_total: 0 → 411

### W1286（2026-11-21 06:07:52）
- pitfalls_total: 409 → 0

### 1286（2026-11-21 04:08:07）
- report_docs: 232 → 233

### W1286（2026-11-21 03:56:53）
- pitfalls_data: None → 21
- pitfalls_flow: None → 220
- pitfalls_js: None → 13
- pitfalls_total: 155 → 409

### W1286（2026-11-21 03:55:37）
- pitfalls_total: 406 → 155

### 1285（2026-11-20 06:25:16）
- report_docs: 231 → 232

### W1285（2026-11-20 04:41:01）
- pitfalls_data: 19 → 20
- pitfalls_total: 405 → 406

### W1285（2026-11-20 03:31:18）
- pitfalls_data: 18 → 19
- pitfalls_total: 404 → 405

### W1285（2026-11-20 03:21:33）
- pitfalls_data: 17 → 18
- pitfalls_total: 403 → 404

### W1285（2026-11-20 03:08:24）
- pitfalls_css: 88 → 90
- pitfalls_total: 401 → 403

### W1284（2026-11-20 00:53:57）
- report_docs: 230 → 231

### W1284（2026-11-20 00:43:21）
- pitfalls_css: 87 → 88
- pitfalls_total: 400 → 401

### W1284（2026-11-20 00:31:55）
- pitfalls_css: 85 → 87
- pitfalls_flow: 218 → 219
- pitfalls_total: 397 → 400

### W1283（2026-11-19 23:28:58）
- report_docs: 229 → 230

### W1283（2026-11-19 23:28:42）
- pitfalls_css: 82 → 85
- pitfalls_flow: 217 → 218
- pitfalls_total: 393 → 397

### W1282（2026-11-19 21:22:31）
- pitfalls_css: 80 → 82
- pitfalls_flow: 216 → 217
- pitfalls_total: 390 → 393

### W1282（2026-11-19 20:35:32）
- pytest_collected: 1791 → 1804
- report_docs: 228 → 229

### W1281（2026-11-19 19:02:35）
- inline_css_pages: 727 → 637

### 1280（2026-11-19 17:53:11）
- inline_css_pages: 865 → 727
- pytest_collected: 1788 → 1791

### 1277（2026-11-19 01:49:42）
- pytest_collected: 1784 → 1788

### W1276（2026-11-19 00:49:04）
- inline_css_pages: 727 → 865
- pitfalls_css: 79 → 80
- pitfalls_total: 389 → 390

### 1276（2026-11-19 00:11:24）
- pitfalls_css: 78 → 79
- pitfalls_total: 388 → 389
- pytest_collected: 1781 → 1784

### W1276（2026-11-19 00:08:38）
- inline_css_pages: 865 → 727

### W1275（2026-11-18 23:07:22）
- inline_css_pages: 727 → 865
- report_docs: 227 → 228

### 1275（2026-11-18 22:09:54）
- inline_css_pages: 866 → 727
- pitfalls_css: 77 → 78
- pitfalls_total: 387 → 388
- pytest_collected: 1776 → 1781

### W1274（2026-11-18 21:16:36）
- pytest_collected: 1773 → 1776

### W1274（2026-11-18 20:50:13）
- pitfalls_css: 76 → 77
- pitfalls_total: 386 → 387
- pytest_collected: 1765 → 1773
- report_docs: 226 → 227

### 1273（2026-11-18 19:21:13）
- report_docs: 225 → 226

### W1273（2026-11-18 19:20:50）
- pitfalls_git: 38 → 39
- pitfalls_total: 385 → 386

### W1273（2026-11-18 19:10:05）
- pitfalls_git: 37 → 38
- pitfalls_total: 384 → 385
- pytest_collected: 1759 → 1765

### W1273（2026-11-18 18:55:04）
- pitfalls_git: 33 → 37
- pitfalls_total: 380 → 384
- pytest_collected: 1753 → 1759

### W1272（2026-11-18 17:27:07）
- pytest_collected: 1751 → 1753

### 1272（2026-11-18 17:02:33）
- pytest_collected: 1750 → 1751

### 1272（2026-11-18 17:00:26）
- pytest_collected: 1749 → 1750

### 1272（2026-11-18 16:57:48）
- pitfalls_git: 32 → 33
- pitfalls_total: 379 → 380
- pytest_collected: 1738 → 1749

### 1271（2026-11-18 08:03:43）
- pitfalls_css: 75 → 76
- pitfalls_total: 378 → 379

### 1271（2026-11-18 05:49:07）
- report_docs: 224 → 225

### 1266（2026-11-18 05:20:58）
- pitfalls_css: 69 → 75
- pitfalls_total: 372 → 378

### 1266（2026-11-18 04:37:24）
- gate_count: 81 → 83

### 1266（2026-11-18 03:39:45）
- pitfalls_css: 61 → 69
- pitfalls_total: 364 → 372
- pytest_collected: 1733 → 1738

### W1266（2026-11-18 02:39:41）
- pytest_collected: 1732 → 1733

### 1266（2026-11-18 02:21:04）
- pytest_collected: 1685 → 1732
- report_docs: 223 → 224

### W1266（2026-11-18 01:17:21）
- report_docs: 222 → 223

### W1266（2026-11-18 01:08:59）
- report_docs: 221 → 222

### W1265（2026-11-18 00:46:13）
- pitfalls_css: 60 → 61
- pitfalls_total: 363 → 364

### W1265（2026-11-17 23:53:04）
- gate_count: 77 → 81
- pitfalls_css: 57 → 60
- pitfalls_total: 360 → 363
- pytest_collected: 1681 → 1685
- report_docs: 220 → 221

### W1265（2026-11-17 21:31:34）
- pitfalls_css: 56 → 57
- pitfalls_total: 359 → 360
- report_docs: 219 → 220

### W1264（2026-11-17 21:03:30）
- pitfalls_css: 54 → 56
- pitfalls_total: 357 → 359

### W1264（2026-11-17 20:56:26）
- report_docs: 213 → 219

### W1264（2026-11-17 20:35:36）
- gate_count: 76 → 77
- pytest_collected: 1680 → 1681

### W1264（2026-11-17 20:26:58）
- report_docs: 209 → 213

### W1264（2026-11-17 20:23:44）
- pitfalls_css: 53 → 54
- pitfalls_total: 356 → 357

### W1264（2026-11-17 20:04:50）
- pitfalls_css: 52 → 53
- pitfalls_total: 355 → 356

### W1264（2026-11-17 19:51:46）
- pitfalls_css: 51 → 52
- pitfalls_total: 354 → 355

### W1264（2026-11-17 19:51:30）
- report_docs: 208 → 209

### W1264（2026-11-17 19:11:26）
- gate_count: 75 → 76
- pytest_collected: 1679 → 1680

### W1264（2026-11-17 18:37:19）
- report_docs: 203 → 208

### W1264（2026-11-17 18:28:43）
- pitfalls_css: 50 → 51
- pitfalls_total: 353 → 354

### W1264（2026-11-17 17:54:09）
- gate_count: 74 → 75
- pytest_collected: 1678 → 1679

### W1263（2026-11-17 17:23:40）
- report_docs: 202 → 203

### W1263（2026-11-17 17:22:48）
- pitfalls_css: 49 → 50
- pitfalls_total: 352 → 353

### W1263（2026-11-17 16:30:51）
- report_docs: 199 → 202

### W1263（2026-11-17 16:28:07）
- pitfalls_css: 48 → 49
- pitfalls_total: 351 → 352

### W1261（2026-11-17 03:03:56）
- pitfalls_flow: 214 → 216
- pitfalls_total: 349 → 351

### 1261（2026-11-17 01:59:09）
- pitfalls_flow: 213 → 214
- pitfalls_total: 348 → 349

### W1261（2026-11-17 00:34:42）
- pitfalls_flow: 212 → 213
- pitfalls_total: 347 → 348

### W1261（2026-11-17 00:32:36）
- pitfalls_flow: 211 → 212
- pitfalls_total: 346 → 347

### W1261（2026-11-17 00:26:27）
- pitfalls_flow: 210 → 211
- pitfalls_total: 345 → 346

### W1261（2026-11-17 00:22:21）
- pitfalls_flow: 209 → 210
- pitfalls_total: 344 → 345

### W1261（2026-11-16 23:40:24）
- pitfalls_flow: 208 → 209
- pitfalls_total: 343 → 344
- report_docs: 198 → 199

### W1261（2026-11-16 23:11:10）
- report_docs: 199 → 198

### W1261（2026-11-16 22:44:49）
- pitfalls_flow: 207 → 208
- pitfalls_total: 342 → 343
- report_docs: 198 → 199

### W1261（2026-11-16 21:37:53）
- pitfalls_flow: 206 → 207
- pitfalls_total: 341 → 342

### W1261（2026-11-16 21:08:03）
- report_docs: 197 → 198

### W1261（2026-11-16 20:52:23）
- icon_allowlist_entries: 71 → 63
- pitfalls_flow: 202 → 206
- pitfalls_total: 337 → 341

### W1260（2026-11-16 19:49:32）
- pitfalls_flow: 199 → 202
- pitfalls_total: 334 → 337

### W1260（2026-11-16 19:47:17）
- report_docs: 192 → 197

### W1259（2026-11-16 19:06:00）
- pitfalls_flow: 198 → 199
- pitfalls_total: 333 → 334

### W1259（2026-11-16 18:40:24）
- pitfalls_flow: 197 → 198
- pitfalls_total: 332 → 333

### W1259（2026-11-16 18:36:14）
- pitfalls_flow: 195 → 197
- pitfalls_total: 330 → 332

### W1259（2026-11-16 17:56:57）
- pitfalls_data: 15 → 17
- pitfalls_flow: 193 → 195
- pitfalls_total: 326 → 330

### W1259（2026-11-16 17:45:53）
- report_docs: 191 → 192

### W1258（2026-11-16 16:06:46）
- report_docs: 190 → 191

### W1257（2026-11-16 15:49:12）
- report_docs: 189 → 190

### W1256（2026-11-16 15:02:00）
- report_docs: 188 → 189

### W1255（2026-11-16 14:31:01）
- report_docs: 187 → 188

### W1252（2026-11-16 13:16:05）
- report_docs: 186 → 187

### W1251（2026-11-16 12:36:47）
- report_docs: 185 → 186

### W1250（2026-11-16 12:17:12）
- report_docs: 184 → 185

### W1249（2026-11-16 11:21:04）
- report_docs: 183 → 184

### W1248（2026-11-15 23:28:22）
- report_docs: 182 → 183

### W1246（2026-11-15 21:53:11）
- csp_covered: 868 → 874
- html_total: 869 → 875
- inline_css_pages: 860 → 866
- scan_files: 867 → 873
- seo_scanned: 867 → 873
- site_reader_html: 630 → 636

### W1245（2026-11-15 21:33:48）
- report_docs: 183 → 182

### W1245（2026-11-15 21:21:05）
- report_docs: 182 → 183

### W1245（2026-11-15 21:18:32）
- csp_covered: 874 → 868
- html_total: 875 → 869
- inline_css_pages: 866 → 860
- scan_files: 873 → 867
- seo_scanned: 873 → 867
- site_reader_html: 636 → 630

### W1245（2026-11-15 21:09:46）
- report_docs: 183 → 182

### W1244（2026-11-15 20:44:17）
- report_docs: 182 → 183

### W1244（2026-11-15 20:06:22）
- csp_covered: 867 → 874
- html_total: 868 → 875
- inline_css_pages: 859 → 866
- scan_files: 866 → 873
- seo_scanned: 866 → 873
- site_data_html: 90 → 91
- site_reader_html: 630 → 636
- visualization_pages: 89 → 90

### W1243（2026-11-15 19:40:30）
- a1_a6_docs: 628 → 629
- a6_docs: 18 → 19

### W1242（2026-11-15 10:05:19）
- a1_a6_docs: 627 → 628
- a6_docs: 17 → 18

### W1241（2026-11-15 09:37:43）
- a1_a6_docs: 626 → 627
- a6_docs: 16 → 17

### W1240（2026-11-15 08:19:19）
- a1_a6_docs: 625 → 626
- a6_docs: 15 → 16

### W1239（2026-11-15 07:54:03）
- a1_a6_docs: 624 → 625
- a6_docs: 14 → 15

### W1238（2026-11-15 07:35:09）
- a1_a6_docs: 623 → 624
- a6_docs: 13 → 14

### 1236（2026-11-15 06:05:57）
- pytest_collected: 1679 → 1678

### W1232（2026-11-14 21:50:57）
- csp_covered: 860 → 867
- html_total: 861 → 868
- inline_css_pages: 852 → 859
- scan_files: 859 → 866
- seo_scanned: 859 → 866
- site_reader_html: 623 → 630

### W1232（2026-11-14 21:20:57）
- pytest_collected: 1672 → 1679

### W1232（2026-11-14 21:14:26）
- gate_count: 71 → 74
- pytest_collected: 1671 → 1672

### 1231（2026-11-14 19:21:00）
- pytest_collected: 1666 → 1671

### 1230（2026-11-14 17:21:34）
- pytest_collected: 1643 → 1666

### 1228（2026-11-14 15:26:28）
- pytest_collected: 1638 → 1643

### W1222（2026-11-14 00:17:54）
- report_docs: 181 → 182

### W1221（2026-11-13 22:48:12）
- report_docs: 180 → 181

### 1220（2026-11-13 08:35:42）
- pitfalls_flow: 191 → 193
- pitfalls_total: 324 → 326
- pytest_collected: 1637 → 1638

### W1218（2026-11-13 07:01:16）
- pytest_collected: 1635 → 1637

### W1217（2026-11-13 06:22:33）
- pytest_collected: 1631 → 1635

### W1216（2026-11-12 07:40:34）
- report_docs: 179 → 180

### W1215（2026-11-12 06:35:09）
- pitfalls_flow: 190 → 191
- pitfalls_total: 323 → 324

### W1215（2026-11-12 05:37:46）
- pytest_collected: 1630 → 1631

### W1215（2026-11-12 05:05:21）
- pitfalls_cascade: None → 26
- pitfalls_css: None → 48
- pitfalls_data: None → 15
- pitfalls_flow: None → 190
- pitfalls_git: None → 32
- pitfalls_js: None → 12
- pitfalls_total: None → 323
- pytest_collected: 1613 → 1630

### W1215（2026-11-12 05:04:56）
- pitfalls_cascade: None → 26
- pitfalls_css: None → 48
- pitfalls_data: None → 15
- pitfalls_flow: None → 190
- pitfalls_git: None → 32
- pitfalls_js: None → 12
- pitfalls_total: None → 323
- pytest_collected: 1613 → 1630

### W1214（2026-11-12 02:21:25）
- pytest_collected: 1612 → 1613

### 1214（2026-11-12 02:10:26）
- pytest_collected: 1605 → 1612
- report_docs: 178 → 179

### 1212（2026-11-12 01:36:48）
- pytest_collected: 1601 → 1605

### 1211（2026-11-12 01:10:42）
- pytest_collected: 1590 → 1601
- report_docs: 177 → 178

### 1210（2026-11-11 23:42:45）
- gate_count: 70 → 71
- pytest_collected: 1580 → 1590
- report_docs: 176 → 177

### 1209（2026-11-11 22:07:48）
- report_docs: 175 → 176

### 1208（2026-11-11 20:52:44）
- gate_count: 69 → 70
- report_docs: 174 → 175

### 1207（2026-11-11 20:23:20）
- pytest_collected: 1579 → 1580
- report_docs: 173 → 174

### 1206（2026-11-11 17:44:23）
- pytest_collected: 1573 → 1579

### W1205（2026-11-11 00:43:29）
- pytest_collected: 1569 → 1573

### W1205（2026-11-11 00:25:45）
- pytest_collected: 1543 → 1569

### W1202（2026-11-10 20:10:08）
- pytest_collected: 1538 → 1543

### W1202（2026-11-10 19:48:51）
- pytest_collected: 1537 → 1538

### W1198（2026-11-10 17:19:07）
- report_docs: 172 → 173

### W1197（2026-11-10 15:19:49）
- pytest_collected: 1536 → 1537

### W1195（2026-11-10 14:26:51）
- pytest_collected: 1535 → 1536

### W1195（2026-11-10 10:51:55）
- report_docs: 171 → 172

### 1193（2026-11-09 23:19:50）
- pytest_collected: 1534 → 1535
- report_docs: 169 → 171

### 1194（2026-11-09 22:59:55）
- pytest_collected: 1533 → 1534

### 1192（2026-11-09 21:43:31）
- report_docs: 168 → 169

### 1192（2026-11-09 21:10:56）
- pytest_collected: 1530 → 1533

### W1191（2026-11-09 20:05:47）
- report_docs: 167 → 168

### W1187（2026-11-09 10:07:58）
- a1_a6_docs: 622 → 623
- a5_docs: 41 → 42

### W1186（2026-11-09 09:41:55）
- a1_a6_docs: 621 → 622
- a5_docs: 40 → 41

### W1185（2026-11-09 09:19:22）
- a1_a6_docs: 620 → 621
- a5_docs: 39 → 40

### W1184（2026-11-09 09:04:49）
- a1_a6_docs: 619 → 620
- a5_docs: 38 → 39

### W1182（2026-11-09 08:23:46）
- a1_a6_docs: 618 → 619
- a5_docs: 37 → 38

### W1181（2026-11-09 07:52:18）
- a1_a6_docs: 617 → 618
- a5_docs: 36 → 37

### W1180（2026-11-09 07:30:56）
- a1_a6_docs: 616 → 617
- a5_docs: 35 → 36

### 1178（2026-11-08 17:30:30）
- gate_count: 68 → 69
- pytest_collected: 1529 → 1530

### 1176（2026-11-08 15:21:26）
- csp_covered: 859 → 860
- html_total: 860 → 861
- inline_css_pages: 851 → 852
- scan_files: 858 → 859
- seo_scanned: 858 → 859
- site_data_html: 89 → 90
- visualization_pages: 88 → 89

### 1170（2026-11-08 11:53:26）
- gate_count: 67 → 68
- pytest_collected: 1528 → 1529

### 1168（2026-11-08 09:31:41）
- gate_count: 66 → 67
- pytest_collected: 1500 → 1528

### W1167（2026-11-08 06:39:33）
- pytest_collected: 1499 → 1500
- report_docs: 166 → 167

### 1167（2026-11-08 06:31:15）
- pytest_collected: 1498 → 1499

### W1167（2026-11-08 06:15:29）
- pytest_collected: 1486 → 1498

### W1167（2026-11-08 05:55:10）
- gate_count: 64 → 66
- pytest_collected: 1482 → 1486

### 1165（2026-11-07 20:33:37）
- pytest_collected: 1481 → 1482

### 1165（2026-11-07 20:28:30）
- gate_count: 63 → 64
- pytest_collected: 1467 → 1481

### W1160（2026-11-07 17:30:36）
- report_docs: 165 → 166

### 1160（2026-11-07 17:28:42）
- pytest_collected: 1466 → 1467

### W1157（2026-11-07 16:15:00）
- pytest_collected: 1465 → 1466

### W1157（2026-11-07 15:05:27）
- methodology_docs: 30 → 28
- pytest_collected: 1464 → 1465
- report_docs: 162 → 165

### W1154（2026-11-07 10:14:52）
- pytest_collected: 1460 → 1464

### W1153（2026-11-07 09:42:50）
- pytest_collected: 1457 → 1460

### W1151（2026-11-07 07:45:05）
- pytest_collected: 1449 → 1455

### W1151（2026-11-07 03:30:24）
- pytest_collected: 1452 → 1455

### 1151（2026-11-07 02:33:02）
- pytest_collected: 1449 → 1452

### W1147（2026-11-06 13:32:39）
- methodology_docs: 28 → 30
- pytest_collected: 1434 → 1449
- report_docs: 161 → 162

### 1149（2026-11-06 11:38:21）
- pytest_collected: 1433 → 1434

### 1149（2026-11-06 11:36:21）
- inline_css_pages: 229 → 851

### 1149（2026-11-06 11:00:09）
- pytest_collected: 1432 → 1433

### 1149（2026-11-06 10:50:13）
- csp_covered: 858 → 859
- html_total: 859 → 860
- methodology_docs: 27 → 28
- pytest_collected: 1430 → 1432
- report_docs: 158 → 161
- scan_files: 857 → 858
- seo_scanned: 857 → 858
- site_reader_html: 622 → 623

### 1149（2026-11-06 10:46:01）
- gate_count: 61 → 63
- inline_css_pages: 331 → 229
- pytest_collected: 1419 → 1430

### W1145（2026-11-06 07:44:23）
- pytest_collected: 1417 → 1419

### W1145（2026-11-06 07:30:21）
- pytest_collected: 1414 → 1417

### W1144（2026-11-06 06:57:33）
- pytest_collected: 1413 → 1414

### W1143（2026-11-06 04:55:13）
- csp_covered: 857 → 858
- html_total: 858 → 859
- inline_css_pages: 330 → 331
- scan_files: 856 → 857
- seo_scanned: 856 → 857
- site_data_html: 88 → 89
- visualization_pages: 87 → 88

### W1143（2026-11-06 04:54:49）
- pytest_collected: 1409 → 1413

### W1142（2026-11-06 03:48:23）
- report_docs: 157 → 158

### W1142（2026-11-06 03:46:16）
- pytest_collected: 1398 → 1409

### W1141（2026-11-06 02:18:28）
- csp_covered: 856 → 857
- html_total: 857 → 858
- scan_files: 855 → 856
- seo_scanned: 855 → 856
- site_root_html: 9 → 10

### 1141（2026-11-06 02:17:02）
- gate_count: 60 → 61
- pytest_collected: 1395 → 1398

### W1139（2026-11-06 01:46:35）
- csp_covered: 857 → 856
- html_total: 858 → 857
- scan_files: 856 → 855
- seo_scanned: 856 → 855
- site_root_html: 10 → 9

### W1138（2026-11-05 13:29:09）
- pytest_collected: 1392 → 1395

### W1138（2026-11-05 13:25:02）
- pytest_collected: 1391 → 1392

### W1138（2026-11-05 12:54:07）
- csp_covered: 856 → 857
- html_total: 857 → 858
- scan_files: 855 → 856
- seo_scanned: 855 → 856
- site_root_html: 9 → 10

### W1137（2026-11-05 09:55:08）
- report_docs: 155 → 157

### W1136（2026-11-05 07:34:12）
- pytest_collected: 1390 → 1391

### W1136（2026-11-05 07:19:07）
- pytest_collected: 1389 → 1390

### W1136（2026-11-05 06:55:12）
- pytest_collected: 1387 → 1389

### W1135（2026-11-05 05:22:15）
- gate_count: 57 → 60
- pytest_collected: 1373 → 1387
- report_docs: 154 → 155

### W1134（2026-11-05 03:42:26）
- pytest_collected: 1367 → 1373
- report_docs: 153 → 154

### W1136（2026-11-05 02:45:13）
- pytest_collected: 1362 → 1367
- report_docs: 152 → 153

### W1136（2026-11-05 02:32:50）
- report_docs: 151 → 152

### W1136（2026-11-05 02:14:32）
- report_docs: 150 → 151

### W1130（2026-11-04 17:52:56）
- pytest_collected: 1357 → 1362

### W1130（2026-11-04 17:48:12）
- report_docs: 149 → 150

### 1130（2026-11-04 17:47:25）
- pytest_collected: 1352 → 1357

### 1126（2026-11-04 17:22:45）
- pytest_collected: 1325 → 1352
- report_docs: 148 → 149

### W1125（2026-11-04 16:41:22）
- report_docs: 147 → 148

### 1127（2026-11-04 16:02:28）
- pytest_collected: 1318 → 1325
- report_docs: 146 → 147

### W1129（2026-11-04 15:42:11）
- report_docs: 145 → 146

### 1129（2026-11-04 15:41:52）
- pytest_collected: 1314 → 1318

### W1128（2026-11-04 15:21:42）
- report_docs: 144 → 145

### 1128（2026-11-04 15:21:14）
- pytest_collected: 1309 → 1314

### 1124（2026-11-04 14:37:29）
- pytest_collected: 1307 → 1309

### W1124（2026-11-04 14:23:27）
- report_docs: 143 → 144

### 1124（2026-11-04 14:16:56）
- pytest_collected: 1297 → 1307

### 1122（2026-11-04 13:31:35）
- pytest_collected: 1289 → 1297

### W1122（2026-11-04 13:07:07）
- pytest_collected: 1286 → 1289

### W1122（2026-11-04 13:03:05）
- pytest_collected: 1287 → 1286

### W1122（2026-11-04 12:48:22）
- pytest_collected: 1286 → 1287

### W1122（2026-11-04 12:47:08）
- report_docs: 142 → 143

### 1122（2026-11-04 12:46:31）
- pytest_collected: 1260 → 1286

### W1123（2026-11-04 12:23:59）
- report_docs: 141 → 142

### 1123（2026-11-04 12:23:35）
- pytest_collected: 1251 → 1260

### W1120（2026-11-04 11:53:35）
- pytest_collected: 1237 → 1251
- report_docs: 140 → 141

### W1121（2026-11-04 11:19:40）
- report_docs: 139 → 140

### 1121（2026-11-04 11:13:31）
- pytest_collected: 1233 → 1237

### W1119（2026-11-04 10:20:50）
- report_docs: 138 → 139

### W1119（2026-11-04 09:46:12）
- pytest_collected: 1232 → 1233

### W1117（2026-11-04 08:16:00）
- pytest_collected: 1231 → 1232

### W1117（2026-11-04 07:50:01）
- pytest_collected: 1230 → 1231

### W1117（2026-11-04 07:46:57）
- pytest_collected: 1221 → 1230
- report_docs: 137 → 138

### W1118（2026-11-04 06:50:30）
- report_docs: 136 → 137

### W1116（2026-11-04 05:31:43）
- pytest_collected: 1220 → 1221

### W1116（2026-11-04 05:29:55）
- pytest_collected: 1202 → 1220
- report_docs: 135 → 136

### W1115（2026-11-03 23:44:31）
- report_docs: 134 → 135

### W1114（2026-11-03 22:34:50）
- pytest_collected: 1201 → 1202
- report_docs: 133 → 134

### 1114（2026-11-03 22:15:12）
- pytest_collected: 1189 → 1201

### 1113（2026-11-03 21:33:38）
- report_docs: 132 → 133

### 1113（2026-11-03 20:56:35）
- report_docs: 132 → 133

### W1112（2026-11-03 20:26:53）
- pytest_collected: 1186 → 1189

### W1112（2026-11-03 19:44:17）
- pytest_collected: 1185 → 1186

### W1112（2026-11-03 18:22:50）
- pytest_collected: 1175 → 1185
- report_docs: 131 → 132

### W1110（2026-11-03 08:52:49）
- pytest_collected: 1174 → 1175

### W1110（2026-11-03 08:21:57）
- pytest_collected: 1161 → 1174

### W1110（2026-11-03 07:56:11）
- report_docs: 130 → 131

### 1110（2026-11-03 07:42:26）
- gate_count: 53 → 57
- pytest_collected: 1158 → 1161

### W1109（2026-11-03 06:47:31）
- report_docs: 129 → 130

### W1108（2026-11-03 05:22:40）
- report_docs: 128 → 129

### 1106（2026-11-03 04:05:23）
- pytest_collected: 1154 → 1158
- report_docs: 126 → 128

### 1105（2026-11-03 01:42:46）
- pytest_collected: 1124 → 1154
- report_docs: 125 → 126

### 1102（2026-11-03 00:50:51）
- pytest_collected: 1119 → 1124

### 1102（2026-11-03 00:14:28）
- report_docs: 124 → 125

### 1102（2026-11-03 00:04:02）
- gate_count: 52 → 53
- pytest_collected: 1112 → 1119

### W1100（2026-11-02 22:11:24）
- report_docs: 123 → 124

### W1099（2026-11-02 13:17:04）
- report_docs: 122 → 123

### W1098（2026-11-02 12:28:31）
- report_docs: 121 → 122

### W1097（2026-11-02 11:38:53）
- pytest_collected: 1108 → 1112

### 1097（2026-11-02 11:21:58）
- report_docs: 120 → 121

### W1096（2026-11-02 10:46:44）
- cognition_docs: 4 → 3
- learn_docs: 5 → 4
- spirit_docs: 5 → 4

### W1091（2026-11-02 10:15:20）
- report_docs: 118 → 120

### W1091（2026-11-02 10:05:06）
- report_docs: 116 → 118

### W1091（2026-11-02 09:36:03）
- cognition_docs: 3 → 4
- learn_docs: 4 → 5
- spirit_docs: 4 → 5

### W1090（2026-11-02 09:04:21）
- report_docs: 115 → 116

### 1090（2026-11-02 09:04:12）
- pytest_collected: 1107 → 1108

### 1089（2026-11-02 08:18:13）
- report_docs: 114 → 115

### W1086（2026-11-02 07:15:36）
- pytest_collected: 1106 → 1107

### W1086（2026-11-02 07:01:30）
- pytest_collected: 1107 → 1106

### 1086（2026-11-02 06:58:16）
- report_docs: 113 → 114

### W1084（2026-11-02 06:30:38）
- pytest_collected: 1098 → 1107
- report_docs: 112 → 113

### 1084（2026-11-02 06:27:15）
- pytest_collected: 1097 → 1098

### W1079（2026-11-02 04:37:01）
- report_docs: 111 → 112

### W1078（2026-11-02 04:08:54）
- report_docs: 110 → 111

### W1076（2026-11-02 01:26:13）
- report_docs: 109 → 110

### W1072（2026-11-01 03:35:08）
- report_docs: 108 → 109

### 1070（2026-11-01 01:07:03）
- report_docs: 106 → 108

### W1069（2026-10-31 17:23:56）
- report_docs: 104 → 106

### 1068（2026-10-31 16:05:22）
- methodology_docs: 26 → 27

### W1067（2026-10-31 15:00:16）
- pytest_collected: 1096 → 1097

### 1066（2026-10-31 12:57:38）
- report_docs: 105 → 104

### W1065（2026-10-31 11:34:35）
- report_docs: 104 → 105

### 1063（2026-10-31 11:23:23）
- pytest_collected: 1095 → 1096

### 1062（2026-10-31 10:51:22）
- report_docs: 103 → 104

### W1059（2026-10-31 08:32:16）
- report_docs: 102 → 103

### W1053（2026-10-31 05:57:39）
- icon_allowlist_entries: None → 71
- pytest_collected: 1094 → 1095
- w864_entries: None → 256

### （未记 W）（2026-10-31 05:57:22）
- icon_allowlist_entries: None → 71
- pytest_collected: 1094 → 1095
- w864_entries: None → 256

### 1053（2026-10-31 05:57:13）
- icon_allowlist_entries: None → 71
- pytest_collected: 1094 → 1095
- w864_entries: None → 256

### W1051（2026-10-31 04:59:56）
- report_docs: 101 → 102

### 1051（2026-10-31 04:53:29）
- pytest_collected: 1087 → 1094

### W1049（2026-10-31 04:11:07）
- report_docs: 100 → 101

### 1047（2026-10-31 02:26:45）
- report_docs: 98 → 100

### 1045（2026-10-31 02:10:44）
- report_docs: 99 → 98

### 1045（2026-10-31 01:59:56）
- report_docs: 97 → 99

### （未记 W）（2026-10-31 01:49:38）
- pytest_collected: 1085 → 1087
- report_docs: 96 → 97

### 1043（2026-10-31 00:40:34）
- report_docs: 95 → 96

### 1042（2026-10-30 23:55:32）
- pytest_collected: 1083 → 1085

### 1042（2026-10-30 23:51:16）
- pytest_collected: 1081 → 1083
- report_docs: 92 → 95

### 1041（2026-10-30 08:18:04）
- pytest_collected: 1080 → 1081

### W1022（2026-10-30 03:27:35）
- pytest_collected: 1077 → 1080

### W1021（2026-10-30 02:50:30）
- pytest_collected: 1069 → 1077

### W1019（2026-10-30 00:59:24）
- pytest_collected: 1055 → 1069

### W1019（2026-10-30 00:45:34）
- pytest_collected: 1052 → 1055

### 1018（2026-10-29 23:28:31）
- report_docs: 90 → 91

### 1016（2026-10-29 13:04:45）
- pytest_collected: 1034 → 1052

### 1014（2026-10-29 12:35:43）
- report_docs: 89 → 90

### 1014（2026-10-29 12:17:41）
- pytest_collected: 1016 → 1034

### 1013（2026-10-29 10:07:15）
- report_docs: 87 → 89

### 1011（2026-10-29 07:44:29）
- a1_a6_docs: 615 → 616
- a5_docs: 34 → 35
- gate_count: 51 → 52
- pytest_collected: 1008 → 1016

### 1010（2026-10-29 07:13:46）
- pytest_collected: 1006 → 1008

### 1009（2026-10-29 07:04:19）
- pytest_collected: 998 → 1006

### 1008（2026-10-29 06:51:48）
- pytest_collected: 997 → 998

### 1007（2026-10-29 06:41:03）
- pytest_collected: 996 → 997

### 1007（2026-10-29 06:37:31）
- gate_count: 50 → 51
- pytest_collected: 987 → 996

### 1006（2026-10-29 06:15:47）
- pytest_collected: 980 → 987

### 1004（2026-10-29 06:01:30）
- pytest_collected: 979 → 980

### 1005（2026-10-29 05:27:39）
- pytest_collected: 973 → 979
- report_docs: 86 → 87

### 1003（2026-10-29 04:37:11）
- pytest_collected: 955 → 973

### W1002（2026-10-29 03:49:31）
- pytest_collected: 946 → 955

### 1001（2026-10-29 00:49:49）
- report_docs: 85 → 86

### W1000（2026-10-29 00:07:10）
- pytest_collected: 945 → 946

### 994（2026-10-28 05:19:36）
- pytest_collected: 938 → 945

### 990（2026-10-27 22:38:06）
- pytest_collected: 937 → 938

### 988（2026-10-27 21:49:35）
- report_docs: 84 → 85

### 987（2026-10-27 20:58:16）
- report_docs: 83 → 84

### 986（2026-10-27 13:06:10）
- report_docs: 82 → 83

### 985（2026-10-27 12:44:27）
- pytest_collected: 931 → 937

### 984（2026-10-27 09:11:54）
- report_docs: 81 → 82

### 984（2026-10-27 08:36:45）
- report_docs: 80 → 81

### 983（2026-10-27 08:09:33）
- report_docs: 78 → 80

### 982（2026-10-27 07:23:38）
- pytest_collected: 929 → 931

### 980（2026-10-27 06:37:15）
- pytest_collected: 925 → 929

### 978（2026-10-27 04:51:07）
- report_docs: 77 → 78

### 976（2026-10-27 03:40:13）
- pytest_collected: 923 → 925

### 975（2026-10-27 02:28:39）
- methodology_docs: 24 → 25

### 974（2026-10-27 02:08:39）
- report_docs: 75 → 77

### W973（2026-10-26 08:21:23）
- pytest_collected: 922 → 923

### W970（2026-10-26 06:46:22）
- pytest_collected: 917 → 922

### W967（2026-10-26 05:53:49）
- pytest_collected: 916 → 917

### W965（2026-10-26 05:20:43）
- pytest_collected: 915 → 916

### W964（2026-10-26 05:11:12）
- pytest_collected: 911 → 915

### W964（2026-10-26 05:03:34）
- pytest_collected: 910 → 911

### W961（2026-10-26 04:03:41）
- pytest_collected: 902 → 910

### W961（2026-10-26 04:01:31）
- gate_count: 49 → 50
- pytest_collected: 900 → 902

### W957（2026-10-26 03:42:46）
- report_docs: 74 → 75

### W957（2026-10-26 03:42:21）
- pytest_collected: 899 → 900

### W956（2026-10-26 02:18:43）
- pytest_collected: 880 → 899

### W955（2026-10-26 01:55:08）
- report_docs: 73 → 74

### （未记 W）（2026-10-26 01:03:36）
- report_docs: 70 → 73

### W949（2026-10-25 22:46:54）
- pytest_collected: 879 → 880

### W946（2026-10-25 22:11:05）
- pytest_collected: 878 → 879

### W940（2026-10-25 21:12:23）
- report_docs: 68 → 70

### W935（2026-10-25 20:11:27）
- report_docs: 67 → 68

### W933（2026-10-25 18:03:48）
- report_docs: 65 → 67

### W931（2026-10-25 17:45:18）
- report_docs: 64 → 65

### W932（2026-10-25 17:26:01）
- pytest_collected: 876 → 878
- report_docs: 62 → 64

### W927（2026-10-25 16:03:23）
- report_docs: 60 → 62

### （未记 W）（2026-10-25 14:34:37）
- report_docs: 59 → 60

### W925（2026-10-25 14:13:01）
- report_docs: 56 → 59

### W920（2026-10-24 22:58:42）
- pytest_collected: 873 → 876

### W917（2026-10-24 21:53:13）
- pytest_collected: 870 → 873

### W916（2026-10-24 21:30:02）
- pytest_collected: 867 → 870

### W908（2026-10-24 20:13:30）
- report_docs: 55 → 56

### W908（2026-10-24 20:05:43）
- pytest_collected: 861 → 867

### W904（2026-10-24 17:49:07）
- a2_docs: None → 44
- a3_docs: None → 215
- a5_docs: None → 34
- a6_docs: None → 13
- cognition_docs: None → 3
- learn_docs: None → 4
- spirit_docs: None → 4

### W903（2026-10-24 01:59:44）
- pytest_collected: 855 → 861

### W902（2026-10-24 01:35:09）
- report_docs: 54 → 55

### W897（2026-10-23 22:08:01）
- pytest_collected: 844 → 855

### W896（2026-10-23 21:39:14）
- pytest_collected: 836 → 844

### W896（2026-10-23 20:46:57）
- inline_css_pages: 850 → 330

### W896（2026-10-23）
- 注：W896 门禁实算口径改造（磁盘扫描→Git 索引）：新增 scripts/tracked_files.py 与 scripts/ci_sim.py ⇒ pytest 收集数 +1。inline_css_pages 本批不动（其 850→330 漂移属并行 W895 在途改动·按 CI-HEAD 实况保持 850）。
- pytest_collected: 836 → 836

### W896（2026-10-23）
- 注：W896 门禁实算口径改造（磁盘扫描→Git 索引）：新增 scripts/tracked_files.py 与 scripts/ci_sim.py ⇒ pytest 收集数 +1。inline_css_pages 本批不动（其 850→330 漂移属并行 W895 在途改动·按 CI-HEAD 实况保持 850）。
- pytest_collected: 835 → 836

### W896（2026-10-23 20:30:21）
- inline_css_pages: 330 → 850
- pytest_collected: 834 → 835

### W893（2026-10-23 20:07:08）
- report_docs: 52 → 53

### W892（2026-10-23 19:58:26）
- report_docs: 53 → 52

### W893（2026-10-23 19:48:01）
- report_docs: 52 → 53

### W891（2026-10-23 19:02:59）
- report_docs: 51 → 52

### W890（2026-10-23 03:48:18）
- report_docs: 50 → 51

### W889（2026-10-23 03:06:49）
- report_docs: 49 → 50

### W887（2026-10-23 02:07:05）
- report_docs: 48 → 49

### W883（2026-10-23 00:26:36）
- gate_count: 48 → 49
- pytest_collected: 823 → 834

### W885（2026-10-22 00:22:02）
- report_docs: 47 → 48

### W884（2026-10-22 23:14:54）
- report_docs: 46 → 47

### W879（2026-10-22 20:55:33）
- inline_css_pages: 850 → 330

### W875（2026-10-22 20:25:37）
- inline_css_pages: 330 → 850

### W877（2026-10-22 20:03:19）
- report_docs: 45 → 46

### 865（2026-10-22 03:04:14）
- report_docs: 44 → 45

### 860（2026-10-22 00:58:31）
- report_docs: 43 → 44

### 860（2026-10-22 00:46:52）
- pytest_collected: 819 → 823

### 860（2026-10-22 00:38:40）
- gate_count: 47 → 48
- pytest_collected: 818 → 819

### （未记 W）（2026-10-22 00:06:13）
- report_docs: 42 → 43

### W851（2026-10-21 23:28:44）
- report_docs: 41 → 42

### 854（2026-10-21 23:08:47）
- report_docs: 40 → 41

### W851（2026-10-21 22:23:40）
- pytest_collected: 797 → 818

### W850（2026-10-21 20:18:49）
- pytest_collected: 787 → 797

### W849（2026-10-21 03:59:13）
- gate_count: 46 → 47
- pytest_collected: 786 → 787

### W842（2026-10-21 01:44:43）
- pytest_collected: 785 → 786

### W827（2026-10-21 01:09:59）
- report_docs: 39 → 40

### W839（2026-10-21 00:46:48）
- pytest_collected: 783 → 785

### W836（2026-10-20 23:36:34）
- pytest_collected: 782 → 783

### W831（2026-10-20 21:57:07）
- report_docs: 38 → 39

### W831（2026-10-20 21:51:51）
- pytest_collected: 770 → 782
- report_docs: 37 → 38

### W830（2026-10-20 21:16:26）
- pytest_collected: None → 770
- report_docs: 36 → 37

### W824（2026-10-20 18:50:49）
- report_docs: 34 → 36

### W818（2026-10-20 18:22:31）
- report_docs: 33 → 34

### W818（2026-10-20 18:17:27）
- report_docs: 32 → 33

### W818（2026-10-20 18:10:18）
- report_docs: 31 → 32

### W818（2026-10-20 18:08:51）
- report_docs: 30 → 31

### W816（2026-10-20 17:28:06）
- report_docs: 29 → 30

### W816（2026-10-20 17:12:48）
- report_docs: 28 → 29

### W809（2026-10-20 11:53:08）
- gate_count: 45 → 46

### W795（2026-10-19 01:13:41）
- report_docs: 27 → 28

### W792（2026-10-18 23:27:20）
- report_docs: 26 → 27

### W790（2026-10-18 21:16:40）
- report_docs: 25 → 26

### W780（2026-10-18 02:51:20）
- gate_count: 44 → 45

### W777（2026-10-17 23:19:43）
- report_docs: 24 → 25

### W775（2026-10-17 22:22:25）
- report_docs: 23 → 24

### W772（2026-10-17 06:58:53）
- report_docs: 22 → 23

### W768（2026-10-16 23:05:24）
- gate_count: 43 → 44

### W762（2026-10-16 21:17:18）
- report_docs: 21 → 22

### W760（2026-10-16 20:31:16）
- report_docs: 20 → 21

### W757（2026-10-16 04:04:21）
- report_docs: 17 → 20

### W755（2026-10-16 03:06:14）
- methodology_docs: 20 → 24

### W751（2026-10-15 22:52:09）
- gate_count: 42 → 43

### W751（2026-10-15 22:35:37）
- gate_count: 41 → 42

### W748（2026-10-15 20:45:56）
- report_docs: 16 → 17

### W742（2026-10-15 00:15:34）
- report_docs: 15 → 16

### W741（2026-10-14 22:42:29）
- report_docs: 14 → 15

### W737（2026-10-14 18:41:08）
- methodology_docs: 31 → 20
- report_docs: None → 14

### W735（2026-10-13 20:35:50）
- methodology_docs: 30 → 31

### W735（2026-10-13 20:01:31）
- methodology_docs: 34 → 30

### W722（2026-10-12 21:22:26）
- a4_docs: None → 209

### W716（2026-10-12）
- methodology_docs: 33 → 34

### W709（2026-10-11）
- gate_count: 40 → 41

### W704（2026-10-11）
- 注：建账批空变更时点标记（W704 批开发迭代产物·终版条件式 append 不可产生·W718 考古注）
- （无变更·例行重跑）
