---
title: データベース2_講義
student_vmdir: "C:\\Users\\pcuser\\vm"
pg_version: "16"
pg_dbcluster: "/var/lib/postgresql/16/main/"
---
# データベースII 講義


PostgreSQLのバージョンは {{pg_version}} です。
データベースクラスターは `{{pg_dbcluster}}` に配置されています。


## 関係代数　
$$
  {\Large R_{sutuden\_club}}=
  \begin{array}{|c|c|c|}
    \hline
    \textbf{student_name} & \textbf{club}& \textbf{title} \\
    \hline
    \text{student1} & \text{tennis} & \text{captain}\\
    \hline
    \text{student2} & \text{chess} & \text{other}\\
    \hline
  \end{array}
$$

$$
  {\Large S_{club\_room}}=
  \begin{array}{|c|c|}
    \hline
    \textbf{club} & \textbf{room} \\
    \hline
    \text{chess} & \text{room_a} \\
    \hline
    \text{tennis} & \text{ room_b} \\
    \hline
    \text{basketball} & \text{room_c} \\
    \hline
  \end{array}
$$

$$
{\Large R_{sutuden\_club} \Join S_{club\_room}} =
  \begin{array}{|c|c|c|}
    \hline
    \textbf{student_name} & \textbf{club}& \textbf{title} & \textbf{room}\\
    \hline
    \text{student1} & \text{tennis} & \text{captain}& \text{room_b}\\
    \hline
    \text{student2} & \text{chess} & \text{other}& \text{room_a}\\
    \hline
  \end{array}
$$


- 選択
  $$
    \sigma_C\left(R_{sutuden\_club} \Join S_{club\_room}\right)
  $$
  これは次の表現と同じである。$R_{sutuden\_club} \Join_C S_{club\_room}$

## SQLでの表現


上記 $R_{sutuden\_club}$に対応するテーブルは次のように書かれる。

<div class="center">
| student_name |   club   |   title   |
|:---------:|:----------:|:----------:|
|   student1    |   tennis    |  captain   |
|   student2    | chess |  other   |
</div>

SQLで $R_{sutuden\_club}$に対応するテーブルを作成するには次のようになる。
```sql
CREATE TABLE student_club (
  student_name TEXT, -- 学生名
  club TEXT, -- 所属クラブ名
  title TEXT -- 役職
);
```

`psql`で実行すると次のようになる。
```psql {#pslq_sample01}
postgres=# CREATE TABLE student_club (
postgres(#   student_name TEXT, -- 学生名
postgres(#   club TEXT, -- 所属クラブ名
postgres(#   title TEXT -- 役職
postgres(# );
CREATE TABLE
```



- [ ] **演習**： `student_club` テーブルから`chess`クラブに所属する学生の名前を取得するSQLを考えて実行せよ。
  <details class="kaitourei save_my_state"><summary>回答例</summary>
  ```sql
  SELECT student_name FROM student_club
    WHERE club = 'chess';
  ```
  </details>


単なるタスクリスト

- [x] 演習: データベースを作成する
- [ ] 演習: テーブルを定義する
- [ ] 演習: データを挿入する


## VMの起動



- [ ] Vagrant 経由で VM を起動する。`vagrant up` を実行する
  ```doscon {#vagrantup .linenos}
  {{student_vmdir}}> vagrant up
  ```

- [ ] `vagrant ssh`を実行する
  ```doscon {#vagrantssh}
  {{student_vmdir}}> vagrant ssh 
  ```

- [ ] `apt` のパッケージ情報の更新
  ```shell-session
  vagrant@my1:~$ sudo apt update
  ```

## Mermaid

アクセス権限
```mermaid
graph TB
  user1(user1)
  user2(user2)
  subgraph schema1
    table1
  end
  user1 -- Own --> schema1
  user1 -- Own, SELECT, INSERT  --> table1
  user2 -- Usage --> schema1
  user2 -- Create --x schema1
```


## 演習課題

- [x] 演習: データベースを作成する
- [ ] 演習: テーブルを定義する
