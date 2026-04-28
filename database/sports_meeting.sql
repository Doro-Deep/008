-- 校园运动会报名管理系统数据库设计
-- 创建数据库
CREATE DATABASE IF NOT EXISTS sports_meeting DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE sports_meeting;

-- 用户表（存储学生和管理员信息）
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名/学号',
    password VARCHAR(255) NOT NULL COMMENT '密码',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    gender ENUM('男', '女') NOT NULL COMMENT '性别',
    class_name VARCHAR(50) COMMENT '班级',
    role ENUM('student', 'admin') DEFAULT 'student' COMMENT '角色：学生/管理员',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 运动项目表
CREATE TABLE IF NOT EXISTS events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_name VARCHAR(100) NOT NULL COMMENT '项目名称',
    event_type ENUM('田赛', '径赛', '集体项目') NOT NULL COMMENT '项目类型',
    gender ENUM('男', '女', '男女不限') NOT NULL COMMENT '适用性别',
    max_participants INT DEFAULT 50 COMMENT '最大参赛人数',
    location VARCHAR(100) COMMENT '比赛地点',
    event_date DATE COMMENT '比赛日期',
    event_time TIME COMMENT '比赛时间',
    status ENUM('报名中', '已截止', '已结束') DEFAULT '报名中' COMMENT '状态',
    description TEXT COMMENT '项目描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_event_type (event_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='运动项目表';

-- 报名表
CREATE TABLE IF NOT EXISTS registrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    event_id INT NOT NULL COMMENT '项目ID',
    status ENUM('待审核', '已通过', '已拒绝') DEFAULT '待审核' COMMENT '审核状态',
    register_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '报名时间',
    review_time TIMESTAMP NULL COMMENT '审核时间',
    reviewed_by INT NULL COMMENT '审核人ID',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by) REFERENCES users(id) ON DELETE SET NULL,
    UNIQUE KEY uk_user_event (user_id, event_id),
    INDEX idx_user_id (user_id),
    INDEX idx_event_id (event_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报名表';

-- 成绩表
CREATE TABLE IF NOT EXISTS results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    registration_id INT NOT NULL COMMENT '报名ID',
    score DECIMAL(10, 2) COMMENT '成绩（数值型，如秒数、米数）',
    score_text VARCHAR(100) COMMENT '成绩文本（如"2分30秒"）',
    rank INT COMMENT '排名',
    entered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '录入时间',
    entered_by INT NOT NULL COMMENT '录入人ID',
    FOREIGN KEY (registration_id) REFERENCES registrations(id) ON DELETE CASCADE,
    FOREIGN KEY (entered_by) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY uk_registration (registration_id),
    INDEX idx_rank (rank)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='成绩表';

-- 插入默认管理员账户（密码：admin123，需在程序中加密）
INSERT INTO users (username, password, name, gender, role) VALUES 
('admin', 'pbkdf2:sha256:260000$rL8xK3Q5$7f8b9c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8', '管理员', '男', 'admin');

-- 插入示例学生账户（密码：123456）
INSERT INTO users (username, password, name, gender, class_name, role) VALUES 
('2023001', 'pbkdf2:sha256:260000$xY9zK1Q2$3f4e5d6c7b8a9d0c1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4', '张三', '男', '计算机2301班', 'student'),
('2023002', 'pbkdf2:sha256:260000$aB2cD3E4$f5e6d7c8b9a0d1c2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5', '李四', '女', '计算机2301班', 'student'),
('2023003', 'pbkdf2:sha256:260000$cD4eF5G6$h7g8f9e0d1c2b3a4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6', '王五', '男', '软件2301班', 'student');

-- 插入示例运动项目
INSERT INTO events (event_name, event_type, gender, max_participants, location, event_date, event_time, status, description) VALUES 
('100米短跑', '径赛', '男', 30, '田径场', '2024-05-15', '09:00:00', '报名中', '男子100米短跑比赛'),
('100米短跑', '径赛', '女', 30, '田径场', '2024-05-15', '09:30:00', '报名中', '女子100米短跑比赛'),
('200米短跑', '径赛', '男', 30, '田径场', '2024-05-15', '10:00:00', '报名中', '男子200米短跑比赛'),
('400米跑', '径赛', '男女不限', 40, '田径场', '2024-05-16', '14:00:00', '报名中', '400米中长跑比赛'),
('跳远', '田赛', '男', 20, '田赛区', '2024-05-16', '09:00:00', '报名中', '男子跳远比赛'),
('跳远', '田赛', '女', 20, '田赛区', '2024-05-16', '10:00:00', '报名中', '女子跳远比赛'),
('跳高', '田赛', '男女不限', 25, '田赛区', '2024-05-17', '09:00:00', '报名中', '跳高比赛'),
('铅球', '田赛', '男', 20, '田赛区', '2024-05-17', '14:00:00', '报名中', '男子铅球比赛'),
('4×100米接力', '集体项目', '男', 10, '田径场', '2024-05-18', '09:00:00', '报名中', '男子4×100米接力赛'),
('拔河比赛', '集体项目', '男女不限', 15, '操场', '2024-05-18', '14:00:00', '报名中', '拔河比赛');
