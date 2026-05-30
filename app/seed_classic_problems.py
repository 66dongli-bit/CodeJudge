from app.database import Base, SessionLocal, engine
from app.models import Problem, TestCase


CLASSIC_PROBLEMS = [
    {
        "title": "最大公约数",
        "description": "输入两个正整数 a 和 b，输出它们的最大公约数。",
        "difficulty": "Easy",
        "tags": "math,classic",
        "test_cases": [
            ("12 18\n", "6\n"),
            ("17 13\n", "1\n"),
        ],
    },
    {
        "title": "判断质数",
        "description": "输入一个整数 n，如果 n 是质数输出 Yes，否则输出 No。",
        "difficulty": "Easy",
        "tags": "math,prime",
        "test_cases": [
            ("17\n", "Yes\n"),
            ("1\n", "No\n"),
            ("100\n", "No\n"),
        ],
    },
    {
        "title": "斐波那契数列",
        "description": "输入 n，输出第 n 个斐波那契数。约定 F(0)=0，F(1)=1。",
        "difficulty": "Easy",
        "tags": "dp,classic",
        "test_cases": [
            ("0\n", "0\n"),
            ("7\n", "13\n"),
            ("10\n", "55\n"),
        ],
    },
    {
        "title": "阶乘末尾零",
        "description": "输入 n，输出 n! 末尾 0 的个数。",
        "difficulty": "Easy",
        "tags": "math,factorial",
        "test_cases": [
            ("5\n", "1\n"),
            ("10\n", "2\n"),
            ("25\n", "6\n"),
        ],
    },
    {
        "title": "回文字符串",
        "description": "输入一个字符串，如果正读和反读相同输出 Yes，否则输出 No。",
        "difficulty": "Easy",
        "tags": "string,palindrome",
        "test_cases": [
            ("level\n", "Yes\n"),
            ("hello\n", "No\n"),
        ],
    },
    {
        "title": "反转整数",
        "description": "输入一个整数，输出它反转后的结果，负号保持在最前面。",
        "difficulty": "Easy",
        "tags": "string,number",
        "test_cases": [
            ("12345\n", "54321\n"),
            ("-120\n", "-21\n"),
        ],
    },
    {
        "title": "数组最大值",
        "description": "第一行输入 n，第二行输入 n 个整数，输出其中的最大值。",
        "difficulty": "Easy",
        "tags": "array,basic",
        "test_cases": [
            ("5\n1 9 3 7 2\n", "9\n"),
            ("4\n-5 -2 -8 -1\n", "-1\n"),
        ],
    },
    {
        "title": "数组去重计数",
        "description": "第一行输入 n，第二行输入 n 个整数，输出不同整数的个数。",
        "difficulty": "Easy",
        "tags": "array,set",
        "test_cases": [
            ("6\n1 2 2 3 3 3\n", "3\n"),
            ("5\n5 5 5 5 5\n", "1\n"),
        ],
    },
    {
        "title": "二分查找",
        "description": "第一行输入 n 和 target，第二行输入升序数组。找到 target 输出下标，找不到输出 -1。",
        "difficulty": "Easy",
        "tags": "binary-search,array",
        "test_cases": [
            ("5 7\n1 3 5 7 9\n", "3\n"),
            ("4 6\n1 2 4 8\n", "-1\n"),
        ],
    },
    {
        "title": "括号匹配",
        "description": "输入只包含 ()[]{} 的字符串，括号完全匹配输出 Yes，否则输出 No。",
        "difficulty": "Medium",
        "tags": "stack,string",
        "test_cases": [
            ("([]{})\n", "Yes\n"),
            ("([)]\n", "No\n"),
            ("((()))\n", "Yes\n"),
        ],
    },
    {
        "title": "合并有序数组",
        "description": "第一行输入 n 和 m，第二行输入 n 个升序整数，第三行输入 m 个升序整数，输出合并后的升序数组。",
        "difficulty": "Easy",
        "tags": "array,two-pointers",
        "test_cases": [
            ("3 3\n1 3 5\n2 4 6\n", "1 2 3 4 5 6\n"),
            ("2 3\n1 10\n2 3 4\n", "1 2 3 4 10\n"),
        ],
    },
    {
        "title": "最长公共前缀",
        "description": "第一行输入 n，接下来 n 行输入字符串，输出它们的最长公共前缀；如果没有公共前缀输出空行。",
        "difficulty": "Easy",
        "tags": "string",
        "test_cases": [
            ("3\nflower\nflow\nflight\n", "fl\n"),
            ("3\ndog\nracecar\ncar\n", "\n"),
        ],
    },
    {
        "title": "字符频次统计",
        "description": "输入一个只包含小写字母的字符串，按字母升序输出出现过的字符及次数，格式为 a:2。",
        "difficulty": "Easy",
        "tags": "hash,string",
        "test_cases": [
            ("banana\n", "a:3 b:1 n:2\n"),
            ("abcabc\n", "a:2 b:2 c:2\n"),
        ],
    },
    {
        "title": "爬楼梯",
        "description": "每次可以爬 1 或 2 阶。输入楼梯阶数 n，输出不同爬法数量。",
        "difficulty": "Easy",
        "tags": "dp,classic",
        "test_cases": [
            ("2\n", "2\n"),
            ("5\n", "8\n"),
        ],
    },
    {
        "title": "买卖股票最佳时机",
        "description": "第一行输入 n，第二行输入每天股价，只能买入一次并卖出一次，输出最大利润。",
        "difficulty": "Easy",
        "tags": "array,greedy",
        "test_cases": [
            ("6\n7 1 5 3 6 4\n", "5\n"),
            ("5\n7 6 4 3 1\n", "0\n"),
        ],
    },
    {
        "title": "移动零",
        "description": "第一行输入 n，第二行输入 n 个整数。保持非零元素相对顺序，把所有 0 移到末尾并输出数组。",
        "difficulty": "Easy",
        "tags": "array,two-pointers",
        "test_cases": [
            ("5\n0 1 0 3 12\n", "1 3 12 0 0\n"),
            ("3\n0 0 1\n", "1 0 0\n"),
        ],
    },
    {
        "title": "矩阵转置",
        "description": "第一行输入 n 和 m，接下来 n 行输入矩阵，输出转置后的矩阵。",
        "difficulty": "Easy",
        "tags": "matrix",
        "test_cases": [
            ("2 3\n1 2 3\n4 5 6\n", "1 4\n2 5\n3 6\n"),
            ("1 2\n7 8\n", "7\n8\n"),
        ],
    },
    {
        "title": "两数之和下标",
        "description": "第一行输入 n 和 target，第二行输入 n 个整数。输出任意一组和为 target 的两个下标，下标从 0 开始。",
        "difficulty": "Medium",
        "tags": "hash,array",
        "test_cases": [
            ("4 9\n2 7 11 15\n", "0 1\n"),
            ("3 6\n3 2 4\n", "1 2\n"),
        ],
    },
    {
        "title": "最长连续递增子序列",
        "description": "第一行输入 n，第二行输入 n 个整数，输出最长连续递增子序列长度。",
        "difficulty": "Easy",
        "tags": "array,dp",
        "test_cases": [
            ("5\n1 3 5 4 7\n", "3\n"),
            ("5\n2 2 2 2 2\n", "1\n"),
        ],
    },
    {
        "title": "岛屿数量",
        "description": "第一行输入 n 和 m，接下来 n 行输入由 0 和 1 组成的网格。上下左右相邻的 1 属于同一岛屿，输出岛屿数量。",
        "difficulty": "Medium",
        "tags": "dfs,bfs,matrix",
        "test_cases": [
            ("4 5\n11110\n11010\n11000\n00000\n", "1\n"),
            ("4 5\n11000\n11000\n00100\n00011\n", "3\n"),
        ],
    },
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        created = 0
        skipped = 0
        for item in CLASSIC_PROBLEMS:
            exists = db.query(Problem).filter(Problem.title == item["title"]).first()
            if exists:
                skipped += 1
                continue

            problem = Problem(
                title=item["title"],
                description=item["description"],
                difficulty=item["difficulty"],
                tags=item["tags"],
                time_limit_seconds=3,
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
        print(f"Classic problems created: {created}, skipped: {skipped}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
