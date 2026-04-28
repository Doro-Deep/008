# 校园运动会报名管理系统

基于 Python Flask + HTML + CSS + MySQL 开发的网页版校园运动会报名管理系统。

## 功能特性

### 学生端功能
- **用户注册/登录**: 学生可以注册账号并登录系统
- **赛事报名**: 浏览可报名的运动项目，进行报名
- **我的报名**: 查看自己的报名记录和审核状态，可取消待审核的报名
- **赛程安排**: 查看所有比赛项目的时间和地点安排
- **比赛成绩**: 查看自己的比赛成绩和排名

### 管理员端功能
- **项目管理**: 添加、编辑、删除运动项目
- **报名审核**: 审核学生的报名申请（通过/拒绝）
- **成绩录入**: 为已通过报名的学生录入比赛成绩
- **排名统计**: 自动计算排名，支持手动调整
- **用户管理**: 查看所有注册学生的信息

## 技术栈

- **后端**: Python 3.8+ + Flask 2.3.3
- **数据库**: MySQL 5.7+
- **ORM**: Flask-SQLAlchemy 3.0.5
- **用户认证**: Flask-Login 0.6.2
- **前端**: HTML5 + CSS3 (无复杂框架)
- **密码加密**: Werkzeug (PBKDF2-SHA256)

## 项目结构

```
sports_meeting/
├── app.py                 # Flask应用主入口
├── config.py              # 配置文件
├── models.py              # 数据库模型
├── requirements.txt       # Python依赖包
├── init_db.py             # 数据库初始化脚本
├── database/
│   └── sports_meeting.sql # 数据库SQL脚本
├── static/
│   └── css/
│       └── style.css      # 样式文件
└── templates/
    ├── base.html          # 基础模板
    ├── login.html         # 登录页面
    ├── register.html      # 注册页面
    ├── student/           # 学生端页面
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── events.html
    │   ├── my_registrations.html
    │   ├── schedule.html
    │   └── results.html
    └── admin/             # 管理员端页面
        ├── base.html
        ├── dashboard.html
        ├── events.html
        ├── event_form.html
        ├── registrations.html
        ├── results.html
        ├── result_form.html
        ├── rankings.html
        └── users.html
```

## 数据库设计

### 用户表 (users)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| username | VARCHAR(50) | 用户名/学号，唯一 |
| password | VARCHAR(255) | 密码（加密存储） |
| name | VARCHAR(50) | 姓名 |
| gender | ENUM | 性别（男/女） |
| class_name | VARCHAR(50) | 班级 |
| role | ENUM | 角色（student/admin） |

### 运动项目表 (events)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| event_name | VARCHAR(100) | 项目名称 |
| event_type | ENUM | 项目类型（田赛/径赛/集体项目） |
| gender | ENUM | 适用性别（男/女/男女不限） |
| max_participants | INT | 最大参赛人数 |
| location | VARCHAR(100) | 比赛地点 |
| event_date | DATE | 比赛日期 |
| event_time | TIME | 比赛时间 |
| status | ENUM | 状态（报名中/已截止/已结束） |
| description | TEXT | 项目描述 |

### 报名表 (registrations)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| user_id | INT | 用户ID（外键） |
| event_id | INT | 项目ID（外键） |
| status | ENUM | 审核状态（待审核/已通过/已拒绝） |
| register_time | TIMESTAMP | 报名时间 |
| review_time | TIMESTAMP | 审核时间 |
| reviewed_by | INT | 审核人ID（外键） |

### 成绩表 (results)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键，自增 |
| registration_id | INT | 报名ID（外键） |
| score | DECIMAL | 成绩（数值型，用于排名计算） |
| score_text | VARCHAR(100) | 成绩文本（用于显示） |
| rank | INT | 排名 |
| entered_at | TIMESTAMP | 录入时间 |
| entered_by | INT | 录入人ID（外键） |

## 环境配置

### 1. 安装 Python

确保已安装 Python 3.8 或更高版本。

```bash
python --version
```

### 2. 安装 MySQL

确保已安装 MySQL 5.7 或更高版本，并记住 root 密码。

### 3. 创建项目目录

将项目代码解压到某个目录，例如 `D:\ai_code\008`

### 4. 安装 Python 依赖

打开命令行，进入项目目录，执行：

```bash
pip install -r requirements.txt
```

### 5. 配置数据库连接

编辑 `config.py` 文件，修改数据库连接配置：

```python
MYSQL_USER = 'root'           # 你的MySQL用户名
MYSQL_PASSWORD = 'password'   # 你的MySQL密码
MYSQL_HOST = 'localhost'      # MySQL主机地址
MYSQL_PORT = 3306             # MySQL端口
MYSQL_DATABASE = 'sports_meeting'  # 数据库名
```

### 6. 初始化数据库

#### 方法一：使用 Python 脚本生成 SQL（推荐）

```bash
python init_db.py
```

这会生成 `database/sports_meeting.sql` 文件，并显示默认账户信息。

#### 方法二：直接使用 MySQL 命令行

1. 登录 MySQL：
```bash
mysql -u root -p
```

2. 执行 SQL 脚本（如果已经生成）：
```sql
source D:/ai_code/008/database/sports_meeting.sql
```

或者手动创建数据库和表，然后通过 Flask 自动创建表结构。

## 运行步骤

### 1. 启动 MySQL 服务

确保 MySQL 服务已启动。

### 2. 运行 Flask 应用

```bash
python app.py
```

如果是第一次运行，Flask 会自动创建数据库表结构。

### 3. 访问系统

打开浏览器，访问：
- 本地访问：http://127.0.0.1:5000
- 局域网访问：http://你的IP地址:5000

## 默认账户

### 管理员账户
- 用户名：`admin`
- 密码：`admin123`

### 学生测试账户
| 用户名 | 密码 | 姓名 | 班级 |
|--------|------|------|------|
| 2023001 | 123456 | 张三 | 计算机2301班 |
| 2023002 | 123456 | 李四 | 计算机2301班 |
| 2023003 | 123456 | 王五 | 软件2301班 |

## 使用说明

### 学生端操作流程

1. **注册账号**: 点击登录页面的"立即注册"，填写学号、密码、姓名等信息
2. **登录系统**: 使用注册的账号登录
3. **查看项目**: 进入"赛事报名"页面，浏览可报名的项目
4. **报名项目**: 点击"立即报名"按钮进行报名
5. **查看状态**: 进入"我的报名"查看报名审核状态
6. **查看赛程**: 进入"赛程安排"查看所有比赛时间安排
7. **查看成绩**: 比赛结束后，进入"比赛成绩"查看自己的成绩和排名

### 管理员端操作流程

1. **登录系统**: 使用管理员账号登录
2. **管理项目**: 进入"项目管理"，添加、编辑或删除运动项目
3. **审核报名**: 进入"报名审核"，审核学生的报名申请
4. **录入成绩**: 进入"成绩录入"，为参赛学生录入比赛成绩
5. **计算排名**: 进入"排名统计"，选择项目后点击"自动计算排名"
6. **查看用户**: 进入"用户管理"，查看所有注册学生的信息

## 常见问题

### Q1: 连接数据库失败怎么办？

检查以下几点：
1. MySQL 服务是否已启动
2. `config.py` 中的数据库配置是否正确
3. MySQL 用户是否有足够的权限
4. 防火墙是否阻止了 3306 端口

### Q2: 密码错误怎么办？

如果忘记密码，可以通过 MySQL 命令行重置：

```sql
USE sports_meeting;
-- 重置管理员密码为 admin123
UPDATE users SET password = '新的哈希值' WHERE username = 'admin';
```

或者运行 `init_db.py` 生成新的 SQL 脚本，然后重新导入。

### Q3: 如何添加新的管理员？

通过 MySQL 命令行直接修改用户角色：

```sql
UPDATE users SET role = 'admin' WHERE username = '用户名';
```

### Q4: 项目报名人数已满怎么办？

管理员可以在"项目管理"中编辑项目，增加 `max_participants`（最大参赛人数）的值。

## 扩展建议

### 功能扩展
- 添加邮件通知功能（报名审核结果、成绩通知）
- 添加图片上传功能（项目图片、获奖照片）
- 添加导出功能（导出报名名单、成绩报表为 Excel）
- 添加权限管理（多级管理员）

### 技术优化
- 使用 Redis 作为 Session 存储
- 添加缓存机制（如 Flask-Caching）
- 添加日志记录
- 添加单元测试

## 课程设计报告要点

如果用于计算机课程设计提交，报告建议包含以下内容：

1. **需求分析**: 系统功能需求、用户角色分析
2. **系统设计**: 架构设计、数据库设计、模块划分
3. **详细设计**: 核心功能实现、关键代码说明
4. **系统测试**: 测试环境、测试用例、测试结果
5. **总结与展望**: 系统特点、存在不足、改进方向

## 许可证

MIT License

## 联系方式

如有问题，请在项目中提交 Issue。
