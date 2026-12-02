# guanzhushou 管住手 · 波段纪律教练（WorkBuddy Skill）

> 一个帮"管不住手的人"做交易行为自检的 WorkBuddy 技能。
> 仅做纪律核对与情绪管理，不提供投资建议、不推荐个股、不预测涨跌。
> 姊妹项目：[swing-discipline](https://github.com/kejijiangxiang/swing-discipline)（自动化推送版，部署在自己的服务器上）。

## 这是什么

当你在 WorkBuddy 里冒出"追不追""可惜没买""加仓摊薄一下"这类冲动时，这个技能会：

1. 识别话里的认知偏差（后悔偏差 / FOMO / 摊薄幻觉 / 消息诱惑 / 扛单）
2. 用**7 条纪律清单**（AND 逻辑，缺一条都不算通过）做行为自检
3. 帮你把自我约束"写死"（触发价 / 止损价 / 目标价 / 仓位，缺一样不交付）
4. 每次回复末尾带纪律自检栏

## 安装

方式一：WorkBuddy 技能市场搜索"管住手"（如已上架）。

方式二：手动安装

```bash
# 把 guanzhushou/ 目录复制到你的用户技能目录
cp -r guanzhushou ~/.workbuddy/skills/
# 重启 WorkBuddy 会话即可生效
```

## 包含什么

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 技能主逻辑：场景路由 / 纪律自检流程 / 认知偏差拆解六步 |
| `references/seven-gates.md` | 7 条门槛通俗版（含计算口径坑位、风险日历） |
| `references/bias-playbook.md` | 冲动话术识别手册（后悔偏差四层马甲、FOMO、摊薄幻觉…） |
| `references/plan-template.md` | 自我约束计划模板 + 退出纪律 + 复盘三问 |
| `scripts/discipline_check.py` | 7 条纪律自检计算器（零依赖，个股/ETF 双模式） |

## 7 条门槛速览

| # | 纪律项 | 白话 |
|---|---|---|
| 1 | 距 MA20 ≤ 0% | 只买均线之下的 |
| 2 | 距 60 日低 3%~8% | 离底近但要避开"止损太近"的证伪桶 |
| 3 | 量比 ≤ 1.2 | 放量的回调是出货 |
| 4 | 主力流出收敛 ≥ -500万 | 资金在跑=陷阱（ETF 用成交额≥5000万替代） |
| 5 | 盈亏比 ≥ 2.0 | 赔率不够，赢了不够输一次 |
| 6 | 非风险日/禁建日 | 黑色周四、交割日、周五不买 |
| 7 | 行动前写死计划 | 写不出来就不通过自检 |

## 计算器用法

```bash
python scripts/discipline_check.py \
  --price 14.10 --ma20 14.99 --low60 13.32 \
  --vol-ratio 1.13 --fund-wan -451 --plan yes

# ETF 模式（第4条用成交额）
python scripts/discipline_check.py --etf \
  --price 0.985 --ma20 0.99 --low60 0.96 \
  --vol-ratio 1.1 --amount-wan 61000 --plan yes
```

## 免责声明

仅供学习与个人行为纪律管理，不构成投资建议。本工具不推荐任何标的、不提供买卖点、不预测涨跌。所有阈值来自作者自身交易记录的迭代，不代表对任何市场有效。股市有风险，入市需谨慎，决策自负盈亏。

## License

MIT
