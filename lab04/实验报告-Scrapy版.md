# 实验四报告：古诗词采集（Scrapy版）

- 班级：2024级数据1241班
- 姓名：赵昱
- 学号：112404260115
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3、Scrapy 2.19.0、MySQL 8.4.11
- GitHub原作业仓库链接：https://github.com/zoey7027/bigdata-collection-labs-112404260115

对应[实验指导书](实验指导书-Scrapy版.md)。四阶段填写这一份报告，最后统一提交。截图放入 `images/`，显示文件名或Notebook单元位置，框出关键代码并用2—3句话解释。只填写真实结果；未完成时填写实际报错和原因。连接密码及认证信息打码。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：启动 Docker Desktop，运行`start‑course.bat`，打开 JupyterLab，使用内置 Terminal 终端
- Terminal中实际工作目录：/home/pwuser/workspace/lab04/shici
- `scrapy.cfg` 的位置：/home/pwuser/workspace/lab04/shici/scrapy.cfg
- 工程名与爬虫名：工程名：`shici`；爬虫名：`tangshi`
- `scrapy list` 的结果：tangshi

**截图：** 版本、工程目录和爬虫名称。


![alt text](images/image.png)


### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 |`div class="typecont"` 下的`<span>`标签，每个 span 对应一首唐诗 |//div[@class='typecont']/span |所有诗词条目全部存放在`class="typecont"`容器内部，每一首诗词封装在独立 span 标签；选取该路径获取全部诗词节点，代码中切片`[:10]`只取前 10 首 |
| 名称 |当前 span 内部`<a>`超链接标签的文本内容 |./a/text() |诗词题目写在 span 的子标签`<a>`内部；使用相对路径`./`，在当前 span 节点范围内提取文本，避免匹配整张页面其他 a 标签 |
| 作者 |span 直接子文本，`<a>`标签外部括号内文字，不属于 a 标签内容 |./text() |作者带括号，是 span 的直接文本节点，不在`<a>`标签里面；取出文本后再通过`replace()`去除左右括号得到纯净作者名 |
| 详情链接 |span 下`<a>`标签的`href`属性，得到相对路径 |./a/@href |详情页面地址保存在 a 标签 href 属性，获取到的是相对 URL，爬虫代码中手动拼接域名`http://www.bspider.top`得到完整访问地址 |

- 列表页实际地址、状态或跳转：http://www.bspider.top/gushiwen/ts，页面正常返回 200，网站会自动补全末尾斜杠，无重定向报错。
- 本轮找到的节点数：10
- 为什么作者不能用 `a/text()` 提取：作者文本不在`<a>`标签内部，`<a>`标签只保存诗词题目；`a/text()`只能拿到诗名，拿不到括号包裹的作者文本。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：`row`是已经筛选出来的单首诗词 span 节点对象，`row.xpath()`在当前这一首诗词节点内部做相对查询；如果循环内反复使用`response.xpath()`，每次都从整个文档查找，会反复拿到页面第一首诗词的数据，全部循环输出相同结果。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。


![alt text](images/image-1.png)
![alt text](images/image-2.png)
![alt text](images/image-3.png)


## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`
- 本阶段实际赋值的字段：`name`、`author`
- `yield item` 所在位置：parse() 循环体内，完成 item["name"]、item["author"] 赋值之后，for 循环内部末尾
- 解释 `print()` 和 `yield` 的区别：`print()` 仅把数据打印输出到终端控制台，只是显示文本，不会交给 Scrapy 框架，无法导出 CSV/JSON，也不能送入 Pipeline 管道；
`yield item` 将完整 Item 对象提交给 Scrapy 引擎，交给导出器或者管道处理；yield 不会终止 for 循环，可以继续处理下一条数据；如果使用 return 会直接结束整个 parse 函数。

**截图：** Item定义和输出代码。


![alt text](images/image-5.png)
![alt text](images/image-6.png)

### 2. CSV保存与回读

- 实际运行命令：scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log
- CSV路径：data/tangshi_list.csv
- 编码与表头顺序：编码`utf‑8‑sig`；表头顺序 `name,author`
- CSV回读记录数（不含表头）：10
- 缺失数量与不同名称数量：缺失数量 0；不同名称数量 10
- `phase2.log` 的 `item_scraped_count`：10

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 |行宫 |元稹 |是 |无差异 |
| 中间一条 |杂诗 |王维 |是 |无差异 |
| 最后一条 |哥舒歌 |西鄙人|是 |无差异 |

**截图：** 实际表头、pandas回读结果及统计。


![alt text](images/image-4.png)

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：/gushiwen/ts/shiwenv_45c396367f59
- 补全后的实际请求地址：http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59
- Request中meta的键名和保存的对象：键名`kk`，保存对象为当前已经赋值 name、author 的`item`
- callback指定的方法：parse_detail
- 接收Item的位置：`parse_detail`函数内通过`response.meta["kk"]`取回 item
- 为什么callback后面不加括号：加括号代表立刻执行该函数；不加括号是传递函数对象本身，交由 Scrapy 在详情页面下载完成之后再调用。
- 为什么不能用一个全局变量保存“当前诗名”：Scrapy 是异步调度，详情响应返回顺序不一定和列表请求顺序一致；全局变量会被循环不断覆盖，拿到错误的诗词数据；每条请求通过 meta 携带独立 item 对象保证数据对应。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整 Item 在`parse_detail()`函数末尾`yield item`输出；删除列表 parse 函数中原有的`yield item`，列表中只产出`scrapy.Request`请求对象。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。


![alt text](images/image-7.png)

### 2. 正文与JSON核对

- 正文XPath：string(//div[@class='contson'])
- 使用 `string(...)` 的原因：正文 div 内部包含`<br>`换行标签，如果直接取 text () 只能获取`<br>`之前一部分文本；`string()`获取节点及其所有后代合并全部文本，保留`<br>`前后全部诗句内容。
- 正文清洗去掉哪些字符，保留哪些内容：去掉换行符`\n`、普通空格；保留诗句文字、标点符号、异文注释。
- JSON路径：data/tangshi_detail.json
- 实际记录数、缺失数、不同名称数量：记录数 10；缺失数 0；不同名称数量 10

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 |是 |是 |是 |无差异 |
| 自选：登鹳雀楼 |是 |是 |是 |无差异 |
| 自选：相思 |是 |是 |是 |无差异 |

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。


![alt text](images/image-8.png)
![alt text](images/image-9.png)

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host |mysql |Docker 网络内 MySQL 服务名 |
| port |3306 |MySQL 服务端口 |
| user |student |教学数据库账号 |
| password | ****** |教学账号密码 |
| database |smartpark_lab |使用的教学数据库库名 |

- 为什么host使用服务名而不是localhost：Docker 环境中`localhost`指向爬虫运行的容器；MySQL 运行在另外独立容器，容器之间通过 Docker 内部服务名`mysql`互相通信，不能使用[localhost](https://localhost)访问其他容器。
- 建表执行结果；已有表是否保留：执行`CREATE TABLE IF NOT EXISTS tangshi`；如果表已经存在会保留原有表与历史数据，不会删除旧记录，仅当表不存在时新建。
- 表中id的作用：自增主键，每条记录拥有唯一 id；插入数据时不需要手动赋值，用于区分不同诗词记录，作为记录唯一标识。

**截图：** 配置（密码打码）、建表及本轮入库前条数。


![alt text](images/image-10.png)
![alt text](images/image-11.png)

### 2. 管道与字段对应

- 连接在哪个方法建立：`open_spider()`，爬虫启动时执行一次。
- 单条数据在哪个方法处理：`process_item()`，每收到一条 Item 就调用一次。
- 管道类怎样在settings.py中启用：在`ITEM_PIPELINES`字典中添加`"shici.pipelines.MySQLPipeline": 300`，数字代表管道执行优先级。
- `commit()` 和 `return item` 分别有什么作用：`commit()` 将游标执行的 INSERT 事务真正提交写入 MySQL 磁盘，不 commit 数据库看不到新增数据；
`return item`把处理完成的 Item 对象交还给 Scrapy 引擎，后续 JSON 导出等功能才可以继续使用该条数据。

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name |name |第 1 个 |
| author |author |第 2 个 |
| content |content |第 3 个 |

**截图：** 管道代码、参数化SQL及启用配置。


![alt text](images/image-12.png)
![alt text](images/image-13.png)

### 3. 本轮入库核对

- 本轮实际运行命令：scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log
- 入库前条数：0
- 入库后条数：10
- 本轮新增条数：10
- 本轮JSON路径和条数：10
- 最后10条数据库记录与JSON是否逐字段一致：是，验证通过
- 是否出现ERROR或弃用警告，分别怎样处理：本次运行没有报错；如果后续出现 `ScrapyDeprecationWarning` 弃用警告，不影响入库功能，可以忽略；如果出现数据库 ERROR，需要检查数据库连接配置、表结构和 SQL。
- 若误运行多次、站点变化或未达到10条，如实说明：无

**截图：** 前后计数与逐字段比较结果。


![alt text](images/image-14.png)

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：`response.xpath()`：是在整个响应页面（当前网页全部源码）范围内匹配 XPath，作用域是整张页面。
`row.xpath()`：`row` 是前面提取出来的单条诗词节点元素，`row.xpath()` 只在这个单独节点内部查找，不会匹配页面其他地方的内容，用来提取这一条对应的名称、作者，防止多条数据之间交叉串取。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：在列表页构造详情请求 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`；通过 `meta` 参数把已经拿到的 name、author 的 item 传给详情回调 `parse_detail`。
在详情回调函数 `parse_detail` 里面先用 `item = response.meta["kk"]` 取回该条 Item，再补充 content 正文字段，最后 `yield item`，完整的 Item 在这里输出，交给管道、导出等后续流程。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：`string(节点)` 会把该节点下所有子标签里面的文本全部合并取出，不会因为里面有换行、`<br>` 等标签只拿到第一行文字，能拿到整首诗文。
验证方法：查看导出的 JSON / 数据库里 content 字段内容，对比网页上全诗；也可以在 Notebook 读取数据库记录，核对每一条正文和网页原文对比，确认后半段没有丢失。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：values 元组顺序 `(item["name"], item["author"], item["content"])`，依次对应 SQL 里 `%s, %s, %s` 三个占位符。
这条入库 SQL 没有去重判断，每次拿到 item 都会执行一次 INSERT；Scrapy 的请求去重只是防止重复发网页请求，不会阻止数据库重复插入。`-O` 只覆盖本地 JSON 文件，不会清空 MySQL 数据库，多次运行爬虫就会新增重复记录。

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 一次 `scrapy crawl` 运行时列表页返回 HTTP 530，Scrapy 提示 `Ignoring response <530 ...>: HTTP status code is not handled or not allowed`，该次运行导出成 `Stored csv feed (0 items)`，CSV 被覆盖成 0 条 | `logs/phase2.log` 第 55—60 行（`Spider opened` → 530 被忽略 → `Stored csv feed (0 items)` → `Closing spider`），同次运行统计里 `downloader/response_status_count/530: 1`、`httperror/response_ignored_count: 1` | 代码和 XPath 都没错，未改动爬虫；原因是站点当时对这次请求返回 530（服务端临时限制），Scrapy 默认不把 530 当正常响应，直接忽略并结束。处理办法是稍后重跑同一条命令，并**用本次运行的 `item_scraped_count` 判断成败，而不是看文件是否存在**（`-O` 会覆盖上一份文件） | 重跑后 `phase2.log` 中 `item_scraped_count: 10`，CSV 回读 10 条、缺失 0、名称不重复（image-4），与网页抽查一致 |
| 报告中 `meta` 键名前后不一致：第三阶段写 `kk`，代码理解题2却写成 `meta={"item": item}` | 第三阶段第1条与 image-7 的爬虫代码都是 `meta={"kk": item}` / `response.meta["kk"]`，只有代码理解题2写法不同 | 修改“代码理解题2”的答案文字，统一为 `kk`，并补上 `self.parse_detail` 与 `response.meta["kk"]`；原因是键名必须与发送时完全一致，写错即 `KeyError: kk` | 修改后报告文字、image-7 代码截图、实际运行结果三处一致 |

- 是否使用AI；用于哪些位置：使用了。① 解释 `response.xpath()` 与 `row.xpath()` 的作用域差别，以及作者文本为什么不能用 `a/text()` 取；② 解释正文用 `string(//div[@class='contson'])` 与 `text()` 对 `<br>` 的差别、`meta` 传参和 `callback` 后不加括号的原因；③ 复核报告文字与截图、代码是否一致，据此改正了代码理解题2 的 `meta` 键名。
- 对AI建议怎样进行网页、代码或数据核对：先在浏览器开发者工具里自己确认结构（`div.typecont` 容器内一首诗一个 `span`、诗名在 `a` 内、括号作者是 `span` 的直接文本、`@href` 为相对链接），确认后再采用对应 XPath；代码层用 `scrapy list`、`print("列表节点数：", len(rows))` 与 `phase*.log` 中的 `item_scraped_count` 对照；数据层在 `实验核对.ipynb` 用 pandas 回读并 `assert`（10 条、表头 `name,author`、缺失 0、`nunique()==10`），入库后把数据库最后 10 条与 JSON 组成元组排序比较，输出“验证通过”。AI 的每条结论都以网页、日志或 Notebook 实际输出为证据，没有截图支撑的说法不采信。

## 提交自查

- [x] 四阶段代码已补全，工程文件已保存。
- [x] CSV、两份JSON和必要日志完整。
- [x] Notebook保留真实统计与核对输出，未用手工数据冒充结果。
- [x] 截图与四阶段对应，解释了关键代码。
- [x] 保留已有数据库数据，没有清表凑数量。
- [x] 密码与认证信息已遮挡，未混入教师答案和无关文件。
- [x] 上传到原GitHub作业仓库（`lab04/`，含工程、Notebook、data、logs、images）。
