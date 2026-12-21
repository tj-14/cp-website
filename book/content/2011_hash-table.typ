#import "@preview/ilm:1.4.0": *
#import table: cell, header
#import "widgets.typ": widget

== Hash Table

=== แนวคิด

Array เข้าถึงช่องที่ $i$ ได้ใน $O(1)$ แต่ index ต้องเป็นจำนวนเต็มขนาดเล็ก ถ้าอยากใช้ชื่อคนหรือเลข 13 หลักเป็น index จะทำอย่างไร

*Hash table* แก้ปัญหานี้ด้วย *hash function* ซึ่งแปลง key ใด ๆ เป็นหมายเลขช่องของ array แล้วเก็บข้อมูลไว้ที่ช่องนั้น จึงค้นหา เพิ่ม และลบคู่ key-value ได้เฉลี่ย $O(1)$

#figure(
  image("../assets/diagrams/hash-table.svg", width: 88%),
  caption: [Hash table แบบ chaining: key ที่ได้ช่องเดียวกันถูกเก็บต่อกันเป็น list],
)

การหาช่องมีสองขั้นตอน

```
hash  = hash_function(key)    // แปลง key เป็นจำนวนเต็ม
index = hash % array_size     // จำกัดให้อยู่ในช่วง 0 ถึง array_size - 1
```

hash function ที่ดีต้องมีสองคุณสมบัติ

- *Deterministic*: key เดิมต้องได้ค่าเดิมทุกครั้ง ไม่เช่นนั้นจะหาข้อมูลที่เคยเก็บไว้ไม่เจอ (จึงสุ่มค่าใหม่ทุกครั้งที่เรียกไม่ได้)
- *กระจายดี*: key ที่ต่างกันควรกระจายไปทั่วทุกช่อง ไม่กองอยู่ไม่กี่ช่อง

=== Polynomial hashing

วิธีแปลงข้อความเป็นตัวเลขที่นิยมคือ *polynomial hashing* ให้ $s[i]$ เป็นรหัส ASCII ของตัวอักษรที่ $i$ และ $A$, $B$ เป็นค่าคงที่ที่เรากำหนด

$ (s[0] A^(n-1) + s[1] A^(n-2) + dots.c + s[n-1] A^0) mod B $

แต่ละตำแหน่งคูณด้วยกำลังของ $A$ ต่างกัน ลำดับของตัวอักษรจึงมีผล ถ้าแค่บวกรหัสรวมกัน `ab` กับ `ba` จะได้ค่าเท่ากันเสมอ

==== ตัวอย่าง

คำว่า `ALLEY` มีรหัส ASCII ดังนี้

#table(
    columns: 5,
    header(
      [A], [L], [L], [E], [Y],
    ),
    [65],[76],[76],[69],[89],
)

ถ้าให้ $A = 3$ และ $B = 97$ จะได้

$ (65 times 3^4 + 76 times 3^3 + 76 times 3^2 + 69 times 3^1 + 89 times 3^0) mod 97 = 52 $

`ALLEY` จึงอยู่ช่องที่ 52

=== ตัวอย่างโปรแกรม

```cpp
#include <bits/stdc++.h>

using namespace std;

const int A = 3;
const int B = 97;

string hash_table[B];

int hash_function(string s) {
  int sm = 0;
  for (auto x : s) {
    sm *= A;
    sm += int(x);
    sm %= B;
  }
  return sm;
}

int main() {
  string s = "ALLEY";
  printf("Hash value of %s is %d\n", s.c_str(), hash_function(s));
  hash_table[hash_function(s)] = s;
}
```

ได้ output แบบนี้

```
Hash value of ALLEY is 52
```

ใน `hash_function` เราไม่ต้องคำนวณ $A^(n-1)$ ตรง ๆ แต่คูณค่าสะสมด้วย $A$ แล้วบวกตัวถัดไป (Horner's method) และ mod ทุกรอบเพื่อไม่ให้ overflow

=== Collision

ค่า hash ของ key ที่ต่างกันอาจได้ index เดียวกัน เรียกว่า *collision* เช่น ถ้า hash("John Smith") และ hash("Sandra Dee") เท่ากัน ทั้งสองต้องอยู่ช่องเดียวกัน
collision หลีกเลี่ยงไม่ได้เพราะจำนวน key ที่เป็นไปได้มากกว่าจำนวนช่อง จึงต้องมีวิธีจัดการ

==== Separate chaining

แต่ละช่องเก็บเป็น list ของทุก key ที่ hash มาลงช่องนั้น การค้นหาต้องไล่ list ในช่องนั้น

==== Open addressing (linear probing)

แต่ละช่องเก็บได้ key เดียว ถ้าช่องที่คำนวณได้ไม่ว่าง ให้ขยับไปช่องถัดไปเรื่อย ๆ จนเจอช่องว่าง การค้นหาเดินแบบเดียวกันและหยุดเมื่อเจอ key หรือเจอช่องว่าง

ลอง insert และ search ทั้งสองวิธี แล้วเลือกตัวอย่าง "ชนกันเยอะ" (7, 14, 21, 28 หาร 7 ลงตัวจึงลงช่อง 0 ทั้งหมด ส่วน 3 แสดงว่า key อื่นก็โดนกลุ่มนี้ขวางได้) เพื่อดูว่า key กองรวมกันอย่างไร

#widget("hash-table")

=== เปรียบเทียบ

#table(
  columns: 3,
  header([], [Separate chaining], [Linear probing]),
  [ค้นหา key ที่ไม่มี], [ไล่ list ของช่องนั้นจนหมด], [เดินจนเจอช่องว่าง],
  [ลบข้อมูล], [ลบออกจาก list ได้เลย], [ลบตรง ๆ ไม่ได้ เพราะช่องว่างจะตัดเส้นทางค้นหาของ key อื่น ต้องทำเครื่องหมาย "เคยมีข้อมูล" (tombstone) แทน],
  [เมื่อข้อมูลเยอะ], [list ยาวขึ้นเรื่อย ๆ], [key กองรวมเป็นกลุ่ม (clustering) และตารางเต็มได้],
  [หน่วยความจำ], [ใช้ pointer เพิ่ม], [ใช้ array เดียว cache ดี],
)

*Load factor* $alpha = n / m$ (จำนวนข้อมูลต่อจำนวนช่อง) บอกความแน่นของตาราง ถ้า hash function กระจายดีและ $alpha$ ไม่เกินค่าคงที่ ทุก operation จะเป็น *เฉลี่ย* $O(1)$ ตารางที่ใช้จริงจึงขยายขนาดเมื่อ $alpha$ สูงเกินไป (คล้าย dynamic array)

=== Hash table ใน STL

```cpp
unordered_map<string, int> cnt;
cnt["apple"]++;
cout << cnt.count("apple");  // 1

unordered_set<int> seen;
seen.insert(42);
```

ใช้งานเหมือน `map` และ `set` แต่ไม่เรียงลำดับ และเร็วกว่า คือเฉลี่ย $O(1)$ ต่อครั้ง

==== ระวัง anti-hash test

hash ของจำนวนเต็มใน STL คือค่าเดิม ผู้ตั้งโจทย์จึงสร้าง input ให้ทุก key ชนกันได้ ทำให้ `unordered_map` ช้าเป็น $O(n)$ ต่อครั้ง (เกิดจริงบน Codeforces)
ถ้ากังวลให้ใช้ `map` หรือใส่ hash function ที่สุ่มด้วยเวลา

```cpp
struct SafeHash {
  static uint64_t splitmix64(uint64_t x) {
    x += 0x9e3779b97f4a7c15;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9;
    x = (x ^ (x >> 27)) * 0x94d049bb133111eb;
    return x ^ (x >> 31);
  }
  size_t operator()(uint64_t x) const {
    static const uint64_t seed = chrono::steady_clock::now().time_since_epoch().count();
    return splitmix64(x + seed);
  }
};

unordered_map<long long, int, SafeHash> safeMap;
```

=== String hashing

Polynomial hash ไม่ได้ใช้แค่ทำตาราง ยังใช้ *เทียบ string ได้ใน $O(1)$* ถ้าคำนวณ hash ของทุก prefix ไว้ก่อน ซึ่งเป็นพื้นฐานของ Rabin-Karp สำหรับค้นหา pattern ใน string (ดูบท Ad-hoc)
ในการใช้จริงควรใช้ modulo เป็นจำนวนเฉพาะขนาดใหญ่ เช่น $10^9 + 7$ และ $A$ ที่สุ่ม เพื่อให้โอกาสที่ string สองตัวชนกันน้อยมาก แต่ถ้าต้องเทียบ string จำนวนมากพร้อมกัน (เช่น หาว่ามีตัวซ้ำใน $10^5$ ตัวหรือไม่) โอกาสที่จะมีสักคู่ชนกันจะสูงขึ้นมาก ให้ใช้ hash สองชุดที่ modulo ต่างกันคู่กัน

=== โจทย์ฝึกฝน (Practice Problems)

ลองทำโจทย์เหล่านี้จาก CSES Problem Set เพื่อฝึกใช้ทักษะจากบทนี้ โดยเริ่มจากโจทย์ที่ง่ายที่สุดก่อน

- #link("https://cses.fi/problemset/task/1640")[Sum of Two Values]
- #link("https://cses.fi/problemset/task/1661")[Subarray Sums II]
- #link("https://cses.fi/problemset/task/1141")[Playlist]

โจทย์เพิ่มเติม: #link("https://cses.fi/problemset/")[CSES Problem Set] และ #link("https://programming.in.th/")[programming.in.th]
