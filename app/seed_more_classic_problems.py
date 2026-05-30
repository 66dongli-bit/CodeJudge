from app.database import Base, SessionLocal, engine
from app.models import Problem, TestCase


def p(title, description, tags, cases, difficulty="Easy", limit=3):
    return {
        "title": title,
        "description": description,
        "difficulty": difficulty,
        "tags": tags,
        "time_limit_seconds": limit,
        "test_cases": cases,
    }


MORE_CLASSIC_PROBLEMS = [
    p("最小公倍数", "输入两个正整数 a 和 b，输出它们的最小公倍数。", "math,gcd", [("12 18\n", "36\n"), ("7 5\n", "35\n")]),
    p("判断闰年", "输入年份 y，如果是闰年输出 Yes，否则输出 No。", "math,date", [("2000\n", "Yes\n"), ("1900\n", "No\n"), ("2024\n", "Yes\n")]),
    p("数字之和", "输入一个整数 n，输出它各位数字之和，负数忽略负号。", "number,string", [("12345\n", "15\n"), ("-908\n", "17\n")]),
    p("统计单词个数", "输入一行英文句子，单词由空格分隔，输出单词数量。", "string,basic", [("hello world\n", "2\n"), ("  one   two three  \n", "3\n")]),
    p("首字母大写", "输入一行英文句子，将每个单词首字母转为大写后输出。", "string", [("hello world\n", "Hello World\n"), ("python code judge\n", "Python Code Judge\n")]),
    p("字符串压缩", "输入一个只包含小写字母的字符串，按连续字符和次数压缩，例如 aaabb 输出 a3b2。", "string", [("aaabbc\n", "a3b2c1\n"), ("abcd\n", "a1b1c1d1\n")]),
    p("罗马数字转整数", "输入一个罗马数字，输出对应整数。", "hash,string", [("III\n", "3\n"), ("MCMXCIV\n", "1994\n")], "Medium"),
    p("有效回文忽略大小写", "输入一行字符串，只保留字母数字并忽略大小写，判断是否回文。", "two-pointers,string", [("A man, a plan, a canal: Panama\n", "Yes\n"), ("race a car\n", "No\n")]),
    p("删除排序数组重复项", "第一行输入 n，第二行输入升序数组，输出去重后的数组。", "array,two-pointers", [("6\n1 1 2 2 3 3\n", "1 2 3\n"), ("4\n1 2 3 4\n", "1 2 3 4\n")]),
    p("旋转数组", "第一行输入 n 和 k，第二行输入数组，将数组向右旋转 k 位后输出。", "array", [("5 2\n1 2 3 4 5\n", "4 5 1 2 3\n"), ("4 1\n9 8 7 6\n", "6 9 8 7\n")]),
    p("数组交集", "第一行输入 n 和 m，第二行和第三行分别输入两个数组，输出它们的去重交集，升序输出。", "set,array", [("4 4\n1 2 2 3\n2 2 4 3\n", "2 3\n"), ("3 3\n1 2 3\n4 5 6\n", "\n")]),
    p("加一", "输入一个非负整数的各位数字，输出加一后的各位数字。", "array,number", [("3\n1 2 9\n", "1 3 0\n"), ("1\n9\n", "1 0\n")]),
    p("缺失数字", "输入 n，第二行输入 0 到 n 中缺失一个数后的 n 个数字，输出缺失数字。", "array,math", [("3\n0 1 3\n", "2\n"), ("5\n0 1 2 3 4\n", "5\n")]),
    p("多数元素", "输入 n 和 n 个整数，输出出现次数超过 n/2 的元素。", "array,hash", [("7\n2 2 1 1 1 2 2\n", "2\n"), ("3\n3 3 4\n", "3\n")]),
    p("第三大的数", "输入 n 和 n 个整数，输出第三大的不同数字；如果不存在第三大，输出最大值。", "array", [("3\n3 2 1\n", "1\n"), ("2\n1 2\n", "2\n")]),
    p("最长递增子序列", "输入 n 和 n 个整数，输出最长严格递增子序列长度。", "dp,array", [("6\n10 9 2 5 3 7\n", "3\n"), ("4\n1 2 3 4\n", "4\n")], "Medium"),
    p("最大子数组和", "输入 n 和 n 个整数，输出连续子数组的最大和。", "dp,array", [("9\n-2 1 -3 4 -1 2 1 -5 4\n", "6\n"), ("3\n-3 -2 -5\n", "-2\n")], "Medium"),
    p("最小路径和", "输入 n 和 m，再输入网格，输出从左上到右下的最小路径和，只能向右或向下。", "dp,matrix", [("2 3\n1 3 1\n1 5 1\n", "6\n"), ("1 3\n1 2 3\n", "6\n")], "Medium"),
    p("不同路径", "输入 m 和 n，机器人从左上到右下只能向右或向下，输出路径数量。", "dp,math", [("3 7\n", "28\n"), ("3 2\n", "3\n")], "Medium"),
    p("零钱兑换", "第一行输入硬币种类 n 和金额 amount，第二行输入硬币面额，输出最少硬币数，无法凑出输出 -1。", "dp", [("3 11\n1 2 5\n", "3\n"), ("1 3\n2\n", "-1\n")], "Medium"),
    p("打家劫舍", "输入 n 和 n 个非负整数，表示每间房的钱，不能偷相邻房间，输出最大金额。", "dp", [("5\n2 7 9 3 1\n", "12\n"), ("4\n1 2 3 1\n", "4\n")], "Medium"),
    p("背包最大价值", "第一行输入 n 和容量 W，接下来 n 行输入重量和价值，输出 0-1 背包最大价值。", "dp,knapsack", [("3 4\n1 15\n3 20\n4 30\n", "35\n"), ("2 5\n6 10\n7 20\n", "0\n")], "Medium"),
    p("编辑距离", "输入两个字符串，输出把第一个字符串变成第二个字符串的最少编辑次数。", "dp,string", [("horse\nros\n", "3\n"), ("intention\nexecution\n", "5\n")], "Hard"),
    p("最长公共子序列", "输入两个字符串，输出它们的最长公共子序列长度。", "dp,string", [("abcde\nace\n", "3\n"), ("abc\ndef\n", "0\n")], "Medium"),
    p("最长回文子串", "输入一个字符串，输出最长回文子串长度。", "string,dp", [("babad\n", "3\n"), ("cbbd\n", "2\n")], "Medium"),
    p("无重复字符最长子串", "输入一个字符串，输出不含重复字符的最长子串长度。", "sliding-window,string", [("abcabcbb\n", "3\n"), ("bbbbb\n", "1\n")], "Medium"),
    p("最小覆盖子串长度", "输入两个字符串 s 和 t，输出 s 中覆盖 t 所有字符的最短子串长度，不存在输出 0。", "sliding-window,string", [("ADOBECODEBANC\nABC\n", "4\n"), ("a\naa\n", "0\n")], "Hard"),
    p("长度最小的子数组", "第一行输入 n 和 target，第二行输入正整数数组，输出和至少为 target 的最短连续子数组长度。", "sliding-window,array", [("6 7\n2 3 1 2 4 3\n", "2\n"), ("3 11\n1 2 3\n", "0\n")], "Medium"),
    p("盛最多水的容器", "输入 n 和 n 个高度，输出能盛最多水的面积。", "two-pointers,array", [("9\n1 8 6 2 5 4 8 3 7\n", "49\n"), ("2\n1 1\n", "1\n")], "Medium"),
    p("三数之和计数", "输入 n 和 n 个整数，输出和为 0 的不同三元组数量。", "two-pointers,array", [("6\n-1 0 1 2 -1 -4\n", "2\n"), ("3\n0 0 0\n", "1\n")], "Medium"),
    p("接雨水", "输入 n 和 n 个柱子高度，输出能接的雨水量。", "two-pointers,array", [("12\n0 1 0 2 1 0 1 3 2 1 2 1\n", "6\n"), ("6\n4 2 0 3 2 5\n", "9\n")], "Hard"),
    p("区间合并", "第一行输入 n，接下来 n 行输入区间 l r，合并重叠区间后按左端点升序输出。", "sort,interval", [("4\n1 3\n2 6\n8 10\n15 18\n", "1 6\n8 10\n15 18\n"), ("2\n1 4\n4 5\n", "1 5\n")], "Medium"),
    p("会议室数量", "第一行输入 n，接下来 n 行输入会议开始和结束时间，输出最少会议室数量。", "heap,interval", [("3\n0 30\n5 10\n15 20\n", "2\n"), ("2\n7 10\n2 4\n", "1\n")], "Medium"),
    p("前 K 个高频元素", "第一行输入 n 和 k，第二行输入 n 个整数，输出出现频率最高的 k 个元素，按频率降序、数值升序。", "heap,hash", [("6 2\n1 1 1 2 2 3\n", "1 2\n"), ("4 1\n4 4 5 5\n", "4\n")], "Medium"),
    p("数组中的第 K 大元素", "第一行输入 n 和 k，第二行输入数组，输出第 k 大元素。", "heap,sort", [("6 2\n3 2 1 5 6 4\n", "5\n"), ("4 4\n7 6 5 4\n", "4\n")], "Medium"),
    p("滑动窗口最大值", "第一行输入 n 和 k，第二行输入数组，输出每个窗口最大值。", "deque,sliding-window", [("8 3\n1 3 -1 -3 5 3 6 7\n", "3 3 5 5 6 7\n"), ("2 1\n1 -1\n", "1 -1\n")], "Hard"),
    p("每日温度", "输入 n 和 n 个温度，输出每一天等待更高温度需要的天数。", "stack,array", [("8\n73 74 75 71 69 72 76 73\n", "1 1 4 2 1 1 0 0\n"), ("3\n30 40 50\n", "1 1 0\n")], "Medium"),
    p("下一个更大元素", "输入 n 和 n 个整数，输出每个元素右侧第一个更大的元素，没有则输出 -1。", "stack,array", [("4\n2 1 2 4\n", "4 2 4 -1\n"), ("3\n3 2 1\n", "-1 -1 -1\n")], "Medium"),
    p("逆波兰表达式求值", "输入一行逆波兰表达式 token，用空格分隔，输出计算结果。", "stack", [("2 1 + 3 *\n", "9\n"), ("4 13 5 / +\n", "6\n")], "Medium"),
    p("最小栈", "第一行输入操作数 n，接下来 n 行输入 push x、pop、top、getMin，输出 top 和 getMin 的结果。", "stack,design", [("5\npush 2\npush 0\ngetMin\npop\ngetMin\n", "0\n2\n"), ("3\npush -1\ntop\ngetMin\n", "-1\n-1\n")], "Medium"),
    p("队列模拟栈", "第一行输入操作数 n，支持 push x、pop、top，输出 pop 和 top 的结果。", "queue,design", [("5\npush 1\npush 2\ntop\npop\ntop\n", "2\n2\n1\n"), ("2\npush 5\npop\n", "5\n")]),
    p("栈模拟队列", "第一行输入操作数 n，支持 push x、pop、peek，输出 pop 和 peek 的结果。", "stack,design", [("5\npush 1\npush 2\npeek\npop\npeek\n", "1\n1\n2\n"), ("2\npush 9\npop\n", "9\n")]),
    p("链表反转数组版", "输入 n 和 n 个整数，按反转链表的结果输出。", "linked-list,array", [("5\n1 2 3 4 5\n", "5 4 3 2 1\n"), ("1\n7\n", "7\n")]),
    p("链表中点数组版", "输入 n 和 n 个整数，输出链表中间节点的值，偶数长度输出第二个中点。", "linked-list,array", [("5\n1 2 3 4 5\n", "3\n"), ("6\n1 2 3 4 5 6\n", "4\n")]),
    p("环形链表数组版", "输入 n 和 pos，pos 表示尾部连接到的下标，-1 表示无环；有环输出 Yes，否则 No。", "linked-list,two-pointers", [("3 1\n", "Yes\n"), ("4 -1\n", "No\n")]),
    p("二叉树最大深度", "输入层序遍历，null 表示空节点，输出二叉树最大深度。", "tree,bfs", [("3 9 20 null null 15 7\n", "3\n"), ("1 null 2\n", "2\n")]),
    p("二叉树层序遍历", "输入二叉树层序遍历，null 表示空节点，按层输出节点值，每层一行。", "tree,bfs", [("3 9 20 null null 15 7\n", "3\n9 20\n15 7\n"), ("1\n", "1\n")], "Medium"),
    p("验证二叉搜索树", "输入二叉树层序遍历，null 表示空节点，是 BST 输出 Yes，否则输出 No。", "tree,dfs", [("2 1 3\n", "Yes\n"), ("5 1 4 null null 3 6\n", "No\n")], "Medium"),
    p("二叉树最近公共祖先", "输入二叉搜索树层序遍历，第二行输入 p 和 q，输出最近公共祖先的值。", "tree,bst", [("6 2 8 0 4 7 9 null null 3 5\n2 8\n", "6\n"), ("6 2 8 0 4 7 9 null null 3 5\n2 4\n", "2\n")], "Medium"),
    p("二叉树直径", "输入二叉树层序遍历，输出二叉树直径长度，长度按边数计算。", "tree,dfs", [("1 2 3 4 5\n", "3\n"), ("1 2\n", "1\n")], "Medium"),
    p("翻转二叉树", "输入二叉树层序遍历，输出翻转后的层序遍历，省略末尾 null。", "tree,bfs", [("4 2 7 1 3 6 9\n", "4 7 2 9 6 3 1\n"), ("2 1 3\n", "2 3 1\n")]),
    p("岛屿最大面积", "第一行输入 n 和 m，接下来 n 行输入 0/1 网格，输出最大岛屿面积。", "dfs,bfs,matrix", [("4 5\n11000\n11000\n00100\n00011\n", "4\n"), ("2 2\n00\n00\n", "0\n")], "Medium"),
    p("腐烂橘子", "输入 n m 和网格，0 空、1 新鲜、2 腐烂，输出所有橘子腐烂所需分钟，无法全部腐烂输出 -1。", "bfs,matrix", [("3 3\n2 1 1\n1 1 0\n0 1 1\n", "4\n"), ("1 2\n0 2\n", "0\n")], "Medium"),
    p("课程表", "第一行输入课程数 n 和先修关系数 m，接下来 m 行输入 a b 表示学 a 前要学 b，可以完成输出 Yes。", "graph,topological-sort", [("2 1\n1 0\n", "Yes\n"), ("2 2\n1 0\n0 1\n", "No\n")], "Medium"),
    p("拓扑排序", "第一行输入 n m，接下来 m 行输入有向边 u v，输出一个拓扑序；若有环输出 Cycle。", "graph,topological-sort", [("3 2\n0 1\n1 2\n", "0 1 2\n"), ("2 2\n0 1\n1 0\n", "Cycle\n")], "Medium"),
    p("最短路径 Dijkstra", "第一行输入 n m s，接下来 m 行输入 u v w，无向图，输出 s 到每个点的最短距离，无法到达输出 -1。", "graph,dijkstra", [("3 3 0\n0 1 2\n1 2 3\n0 2 10\n", "0 2 5\n"), ("3 1 0\n0 1 5\n", "0 5 -1\n")], "Medium"),
    p("并查集连通性", "第一行输入 n 和操作数 q，支持 union a b、query a b，输出 query 结果 Yes/No。", "union-find", [("4 4\nunion 0 1\nquery 0 1\nquery 1 2\nunion 2 3\n", "Yes\nNo\n"), ("3 2\nquery 0 2\nunion 0 2\n", "No\n")], "Medium"),
    p("朋友圈数量", "输入 n 和 n 行邻接矩阵，输出朋友圈数量。", "union-find,dfs", [("3\n1 1 0\n1 1 0\n0 0 1\n", "2\n"), ("3\n1 0 0\n0 1 0\n0 0 1\n", "3\n")], "Medium"),
    p("单词搜索", "输入 n m 和字符网格，最后一行输入单词，判断是否能通过上下左右相邻路径组成单词。", "backtracking,matrix", [("3 4\nABCE\nSFCS\nADEE\nABCCED\n", "Yes\n"), ("3 4\nABCE\nSFCS\nADEE\nABCB\n", "No\n")], "Medium"),
    p("全排列数量", "输入 n，输出 1 到 n 的全排列数量。", "backtracking,math", [("3\n", "6\n"), ("5\n", "120\n")]),
    p("子集数量", "输入 n，输出 n 个不同元素的子集数量。", "backtracking,math", [("3\n", "8\n"), ("0\n", "1\n")]),
    p("组合总和数量", "第一行输入 n 和 target，第二行输入 n 个正整数，每个数可重复使用，输出组合数量。", "backtracking,dp", [("4 7\n2 3 6 7\n", "2\n"), ("3 8\n2 3 5\n", "3\n")], "Medium"),
    p("N 皇后数量", "输入 n，输出 n 皇后的不同解法数量。", "backtracking", [("4\n", "2\n"), ("1\n", "1\n")], "Hard"),
    p("括号生成数量", "输入 n，输出 n 对括号能生成的合法括号字符串数量。", "backtracking,dp", [("3\n", "5\n"), ("1\n", "1\n")], "Medium"),
    p("快速幂", "输入整数 a、n、mod，输出 a^n mod mod。", "math,fast-power", [("2 10 1000\n", "24\n"), ("3 0 7\n", "1\n")]),
    p("埃氏筛质数计数", "输入 n，输出小于 n 的质数个数。", "math,prime", [("10\n", "4\n"), ("2\n", "0\n")], "Medium"),
    p("丑数判断", "输入一个整数 n，如果它的质因子只包含 2、3、5，输出 Yes，否则输出 No。", "math", [("6\n", "Yes\n"), ("14\n", "No\n")]),
    p("快乐数", "输入 n，判断是否为快乐数，是输出 Yes，否则输出 No。", "hash,math", [("19\n", "Yes\n"), ("2\n", "No\n")]),
    p("位 1 的个数", "输入一个非负整数 n，输出二进制表示中 1 的个数。", "bit", [("11\n", "3\n"), ("128\n", "1\n")]),
    p("只出现一次的数字", "输入 n 和 n 个整数，其他数字都出现两次，只有一个出现一次，输出它。", "bit,array", [("5\n2 2 1 4 4\n", "1\n"), ("3\n7 8 7\n", "8\n")]),
    p("汉明距离", "输入两个整数 x 和 y，输出它们二进制位不同的个数。", "bit", [("1 4\n", "2\n"), ("3 1\n", "1\n")]),
    p("整数反转溢出判断", "输入 32 位有符号整数，反转后如果溢出输出 0。", "number", [("123\n", "321\n"), ("1534236469\n", "0\n")]),
    p("字符串转整数 atoi", "输入一行字符串，按 atoi 规则转为 32 位有符号整数。", "string,number", [("42\n", "42\n"), ("   -42\n", "-42\n"), ("4193 with words\n", "4193\n")], "Medium"),
    p("有效数独", "输入 9 行数独棋盘，空格用 . 表示，判断当前棋盘是否合法。", "hash,matrix", [("5 3 . . 7 . . . .\n6 . . 1 9 5 . . .\n. 9 8 . . . . 6 .\n8 . . . 6 . . . 3\n4 . . 8 . 3 . . 1\n7 . . . 2 . . . 6\n. 6 . . . . 2 8 .\n. . . 4 1 9 . . 5\n. . . . 8 . . 7 9\n", "Yes\n")], "Medium"),
    p("螺旋矩阵", "输入 n m 和矩阵，按螺旋顺序输出所有元素。", "matrix", [("3 3\n1 2 3\n4 5 6\n7 8 9\n", "1 2 3 6 9 8 7 4 5\n"), ("2 3\n1 2 3\n4 5 6\n", "1 2 3 6 5 4\n")], "Medium"),
    p("矩阵置零", "输入 n m 和矩阵，如果某个元素为 0，则将所在行和列全部置 0 后输出矩阵。", "matrix", [("3 3\n1 1 1\n1 0 1\n1 1 1\n", "1 0 1\n0 0 0\n1 0 1\n"), ("2 2\n0 1\n1 1\n", "0 0\n0 1\n")], "Medium"),
    p("搜索二维矩阵", "第一行输入 n m target，接下来输入每行升序且整体升序的矩阵，找到输出 Yes，否则 No。", "binary-search,matrix", [("3 4 3\n1 3 5 7\n10 11 16 20\n23 30 34 60\n", "Yes\n"), ("3 4 13\n1 3 5 7\n10 11 16 20\n23 30 34 60\n", "No\n")], "Medium"),
    p("删除倒数第 N 个节点数组版", "第一行输入链表长度 len 和 n，第二行输入链表节点值，删除倒数第 n 个节点后输出链表。", "linked-list,two-pointers", [("5 2\n1 2 3 4 5\n", "1 2 3 5\n"), ("1 1\n7\n", "\n")], "Medium"),
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        created = 0
        skipped = 0
        for item in MORE_CLASSIC_PROBLEMS:
            exists = db.query(Problem).filter(Problem.title == item["title"]).first()
            if exists:
                skipped += 1
                continue

            problem = Problem(
                title=item["title"],
                description=item["description"],
                difficulty=item["difficulty"],
                tags=item["tags"],
                time_limit_seconds=item["time_limit_seconds"],
            )
            problem.test_cases = [
                TestCase(
                    input_data=input_data,
                    expected_output=expected_output,
                    is_sample=index == 0,
                )
                for index, (input_data, expected_output) in enumerate(item["test_cases"])
            ]
            db.add(problem)
            created += 1

        db.commit()
        print(f"More classic problems created: {created}, skipped: {skipped}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
