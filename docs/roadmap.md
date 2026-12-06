Autonomous Hand Gesture Quadcopter Roadmap
Phase 0 — Project Foundation（已完成）
目标：
建立工程基础。
完成：
GitHub repository
Project documentation
Architecture design
Development workflow
技术：
Git
GitHub
Markdown
AI-assisted development workflow
Phase 1 — Vision MVP（已实现，当前验证阶段）
2026-12-06 状态更新：

- 已实现离线摄像头采集、21 个关键点、几何特征提取、六种手势及 unknown 分类、可视化。
- 已支持采集分辨率与轻量/完整模型选项；默认 1280×720、完整模型。
- 已完成宽高比修正、实际分辨率/手部像素尺寸诊断、字号放大与自动换行。
- 已有 16 项自动回归测试；用户实测反馈可识别距离明显增加，尚未量化最大距离和准确率。
- 采集设备的图像细节可能是剩余限制，需要不同设备、距离与光照条件的对照验证。

目标：
完成电脑端视觉手势识别闭环。
系统：
Camera
 ↓
OpenCV
 ↓
MediaPipe Hands
 ↓
Gesture Classifier
 ↓
Visualization
功能：
摄像头读取
手部检测
21关键点提取
基础手势识别
FPS显示
支持手势：
Open Palm
Fist
Thumb Up
Thumb Down
Point Left
Point Right
技术：
Computer Vision:
OpenCV
MediaPipe
算法：
Landmark geometry
Finger state estimation
Rule-based classification
评价指标：
Recognition accuracy
FPS
Detection latency
Phase 2 — Robust Gesture Engine（待开始）
目标：
提高识别稳定性。
增加：
Temporal Filtering
解决：
单帧误识别。
方法：
Sliding Window
Majority Voting
Confidence Threshold
Debounce
后续特征优化：
Phase 1 已实现 Finger angle、Distance ratio 和 Direction vector。
Phase 2 可基于误识别样本继续优化手指状态与规则，但时序滤波尚未实现。
后续视觉实验：
比较不同摄像头、真实采集分辨率、光照与距离，记录检测成功率、分类结果和 FPS。
必要时评估人体姿态引导的手部 ROI；裁剪不能恢复原始图像中缺失的细节。
Phase 3 — Intelligent Decision Layer
目标：
将视觉结果转换为可靠行为。
增加：
Finite State Machine
例如：
IDLE

↓

READY

↓

CONTROL

↓

LANDING
增加：
Safety Layer：
Command timeout
Emergency stop
Gesture confirmation
Invalid state rejection
技术：
State Machine
Behavior Logic
Safety Engineering
Phase 4 — Embedded Deployment
目标：
从电脑迁移到机载计算。
硬件：
候选：
Raspberry Pi
Jetson Nano
Orange Pi
系统：
Camera

↓

Edge Device

↓

Inference

↓

Command
技术：
Linux
Python deployment
Hardware interface
Phase 5 — Flight Controller Integration
目标：
连接真实无人机。
架构：
Vision Computer

↓

UART

↓

Flight Controller

↓

ESC

↓

Motor
协议：
优先：
MSP (Betaflight)
未来：
MAVLink (PX4)
学习：
Serial Communication
Packet Format
CRC
Command Protocol
Phase 6 — Control Algorithm Enhancement
目标：
加入自己的控制算法。
重点：
Motion Command Smoothing
避免：
突然：
左移100%
改为：
渐进控制。
方法：
Rate Limiter
Low Pass Filter
Visual Servoing
目标：
让无人机根据视觉误差运动。
例如：
手在画面右侧：
产生：
向右移动。
核心：
Image Error:
target position

-

image center
控制：
P Controller
PID Controller
Phase 7 — Advanced AI Perception
目标：
提升AI能力。
替换：
Rule-based classifier
为：
机器学习模型。
方案：
Static Gesture
输入：
21×3 landmarks
模型：
MLP
SVM
Random Forest
Dynamic Gesture
输入：
gesture sequence
模型：
LSTM
GRU
Transformer Encoder
Phase 8 — Fully Autonomous Embedded System
最终目标：
完整离线无人机平台。
系统：
Camera

↓

Vision AI

↓

Decision

↓

Control

↓

Flight Controller

↓

Drone
特点：
Offline
Real-time
Embedded
Modular
