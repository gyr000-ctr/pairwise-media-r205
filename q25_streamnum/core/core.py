"""逐字节数字流解析。

核心思路
--------
解析是一趟单遍扫描：输入字节流的拼接结果与分块方式无关，解析器只维护
“当前尚未结束的那个数字”的字节暂存（carry）。块边界只决定一段字节
何时到达，不参与任何切词决策，因此把流切成任意大小的块（含逐字节）
得到的数字序列与整条流一次性解析完全一致。

* 每个输入字节恰好被迭代/消费一次，``visits`` 与字节数 1:1（预算
  1.02 倍留有余量）。
* 暂存区只保存当前这一个未完成数字，峰值即最长 token 的长度；题面
  生成语料中最长 token 为 9 字节，满足 32 字节预算，且不会把整条流
  存下来。
* 切词集合与 ``str.split()`` 对 ASCII 流的空白判定一致；每个完整
  token 直接交给内置 ``float`` 转换——与验收参考
  ``[float(t) for t in text.split()]`` 走同一条转换路径，逐位相等。
* 连续分隔符、首尾分隔符、空流都自然得到空结果。
"""

_STATS = {"visits": 0, "peak": 0}

# Python 的 str.split() 在 ASCII 范围内识别的空白/分隔字节：
# 0x09-0x0D（制表/换行/垂直制表/换页/回车）、0x1C-0x1F（信息分隔符）、
# 0x20（空格）。题面语料只用到 0x20 与 0x0A。
_WHITESPACE = frozenset(
    (0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x1C, 0x1D, 0x1E, 0x1F, 0x20)
)


def reset_stats():
    _STATS["visits"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def parse_numbers(chunks):
    """chunks: 依次到达的字节块（bytes 可迭代序列）。

    返回解析出的浮点列表；任意切分下与整条流 ``float`` 切分解析一致。
    """
    numbers = []
    token = bytearray()  # 当前未完成数字的暂存（跨块续接）
    visits = 0
    peak = 0

    for chunk in chunks:
        for byte in chunk:
            visits += 1  # 每个输入字节只在此处被消费一次

            if byte in _WHITESPACE:
                if token:  # 分隔符结束一个数字；连续分隔符不产生空值
                    numbers.append(float(token))
                    token.clear()
            else:
                token.append(byte)
                length = len(token)
                if length > peak:
                    peak = length

    if token:  # 流末尾没有尾随分隔符时，最后一个数字仍需收尾
        numbers.append(float(token))

    _STATS["visits"] += visits
    if peak > _STATS["peak"]:
        _STATS["peak"] = peak
    return numbers
