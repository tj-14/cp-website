#import "@preview/ilm:1.4.0": *
#import table: cell, header

== Graph Structure

กราฟ (graph) คือโครงสร้างข้อมูลที่เก็บ *ความสัมพันธ์ระหว่างสิ่งของ* ประกอบด้วยสองส่วน

- *vertex* หรือ *node* (โหนด): สิ่งของ เช่น เมือง คน หรือเว็บไซต์
- *edge* (เส้นเชื่อม): ความสัมพันธ์ระหว่างสิ่งของสองชิ้น เช่น ถนนระหว่างเมือง หรือการเป็นเพื่อนกัน

เขียนย่อว่า $G = (V, E)$ เมื่อ $V$ คือเซตของ vertex และ $E$ คือเซตของ edge

=== ตัวอย่างกราฟ

#figure(
  image("../assets/diagrams/undirected-graph.svg", width: 82%),
  caption: [กราฟไม่มีทิศทางที่มี 5 vertex และ 7 edge],
)

กราฟนี้มี $V = {0, 1, 2, 3, 4}$ และ $E = {01, 12, 23, 34, 04, 03, 14}$ โดย $01$ หมายถึง edge ระหว่าง vertex 0 กับ 1
ตำแหน่งที่วาดไม่มีความหมาย กราฟเดียวกันวาดได้หลายแบบ สิ่งที่สำคัญคือ *ใครเชื่อมกับใคร*

โจทย์มักไม่บอกตรง ๆ ว่าเป็นกราฟ ให้ถามตัวเองว่าอะไรคือ vertex และอะไรคือ edge

#table(
  columns: 3,
  header([สถานการณ์], [vertex], [edge]),
  [แผนที่ถนน], [เมือง], [ถนน],
  [social network], [คน], [การเป็นเพื่อน],
  [ตารางเขาวงกต], [ช่องที่เดินได้], [ช่องที่อยู่ติดกัน],
  [วิชาที่ต้องเรียนก่อน], [วิชา], [วิชาหนึ่งต้องเรียนก่อนอีกวิชา],
)

=== ชนิดของกราฟ

- *Undirected graph*: edge ไม่มีทิศทาง ถ้าไปจาก $u$ ถึง $v$ ได้ก็กลับได้ เช่น ถนนสองทาง
- *Directed graph*: edge มีทิศทาง $u -> v$ ไปได้ทางเดียว เช่น ถนนวันเวย์ หรือการกดติดตาม
- *Weighted graph*: edge มีค่าน้ำหนัก เช่น ระยะทางหรือค่าใช้จ่าย
- *Unweighted graph*: edge ทุกเส้นนับเท่ากัน
- *Simple graph*: ไม่มี self-loop (edge จาก vertex ไปหาตัวเอง) และไม่มี edge ซ้ำระหว่างคู่เดิม

ลองวาดกราฟเองได้ที่ Introduction to Graphs ของ CS Academy #footnote[https://csacademy.com/lesson/introduction_to_graphs/]

=== คำศัพท์

- *degree*: จำนวน edge ที่ติดกับ vertex หนึ่ง (ในรูปด้านบน vertex 0 มี degree 3)
- *path*: ลำดับของ vertex ที่เดินตาม edge ได้ เช่น $2, 1, 4$
- *cycle*: path ที่เริ่มและจบที่ vertex เดิมโดยไม่ใช้ edge ซ้ำ เช่น $0, 1, 4, 0$
- *connected component*: กลุ่ม vertex ที่เดินถึงกันได้ทั้งหมด
- *tree*: กราฟที่ connected และไม่มี cycle มี edge พอดี $|V| - 1$ เส้น

ในกราฟไม่มีทิศทาง ผลรวม degree ของทุก vertex เท่ากับ $2|E|$ เสมอ เพราะ edge แต่ละเส้นถูกนับจากปลายทั้งสองข้าง

ในกราฟมีทิศทาง degree แยกเป็นสองแบบ

- *indegree*: จำนวน edge ที่ชี้เข้ามา
- *outdegree*: จำนวน edge ที่ชี้ออกไป

=== การเก็บกราฟ (representation)

มีสามวิธีหลัก แต่ละวิธีเร็วในงานต่างกัน (ลองเล่นได้ที่ Graph Representation ของ CS Academy #footnote[https://csacademy.com/lesson/graph_representation/])

==== Adjacency matrix

ใช้ตาราง $n times n$ เก็บว่า edge ระหว่างคู่ vertex มีหรือไม่

- ตรวจว่ามี edge จาก $u$ ไป $v$ ได้ใน $O(1)$
- ใช้หน่วยความจำ $O(n^2)$ เช่น $n = 10^5$ ต้องใช้ $10^10$ ช่อง ซึ่งเป็นไปไม่ได้
- เหมาะกับกราฟหนาแน่นหรือ $n$ เล็ก (ไม่เกินไม่กี่พัน)

```cpp
vector<vector<int>> adj(n, vector<int>(n, 0));
adj[u][v] = 1;
adj[v][u] = 1; // ถ้าเป็น undirected graph
```

==== Adjacency list

เก็บรายชื่อเพื่อนบ้านของแต่ละ vertex

- ใช้หน่วยความจำ $O(V+E)$
- เหมาะกับกราฟส่วนใหญ่ในการแข่งขัน
- ไล่เพื่อนบ้านของ vertex หนึ่งได้เร็ว เพราะไม่ต้องดูคู่ที่ไม่มี edge

```cpp
vector<vector<int>> adj(n);
adj[u].push_back(v);
adj[v].push_back(u); // ถ้าเป็น undirected graph
```

ถ้าเป็น weighted graph ให้เก็บ pair

```cpp
vector<vector<pair<int, int>>> adj(n);
adj[u].push_back({v, w});
```

==== Edge list

เก็บ edge ทั้งหมดเป็นรายการ `(u, v, w)` เหมาะกับอัลกอริทึมที่ไล่ทุก edge เช่น Kruskal และ Bellman-Ford

```cpp
vector<tuple<int, int, int>> edges;  // (u, v, w)
edges.push_back({u, v, w});
```

#table(
  columns: 4,
  header([], [Adjacency matrix], [Adjacency list], [Edge list]),
  [หน่วยความจำ], [$O(V^2)$], [$O(V + E)$], [$O(E)$],
  [มี edge $u v$ ไหม], [$O(1)$], [$O("deg"(u))$], [$O(E)$],
  [ไล่เพื่อนบ้านของ $u$], [$O(V)$], [$O("deg"(u))$], [$O(E)$],
)

=== อ่านกราฟจาก input

โจทย์ส่วนใหญ่ให้ $n$ (จำนวน vertex) และ $m$ (จำนวน edge) ตามด้วย edge ทีละบรรทัด

```cpp
int n, m;
cin >> n >> m;
vector<vector<int>> adj(n + 1);  // vertex หมายเลข 1..n
for (int i = 0; i < m; i++) {
  int u, v;
  cin >> u >> v;
  adj[u].push_back(v);
  adj[v].push_back(u);
}
```

ตรวจให้ดีสองเรื่อง: โจทย์ใช้หมายเลข vertex เริ่มที่ 0 หรือ 1 และ edge มีทิศทางหรือไม่ (ถ้ามี ให้ลบบรรทัด `adj[v].push_back(u)`)

=== Traversal

การเดินสำรวจกราฟ (BFS และ DFS) ใช้เวลา $O(V + E)$ บน adjacency list อ่านต่อพร้อม widget ให้ลองเดินทีละขั้นในบท Graph Algorithm

=== โจทย์ฝึกฝน (Practice Problems)

ลองทำโจทย์เหล่านี้จาก CSES Problem Set เพื่อฝึกใช้ทักษะจากบทนี้ โดยเริ่มจากโจทย์ที่ง่ายที่สุดก่อน

- #link("https://cses.fi/problemset/task/1192")[Counting Rooms]
- #link("https://cses.fi/problemset/task/1193")[Labyrinth]
- #link("https://cses.fi/problemset/task/1666")[Building Roads]

โจทย์เพิ่มเติม: #link("https://cses.fi/problemset/")[CSES Problem Set] และ #link("https://programming.in.th/")[programming.in.th]
