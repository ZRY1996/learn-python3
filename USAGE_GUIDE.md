# STL牙冠最低点查找器 - 使用指南

## 🎯 功能概述

这个工具可以帮你：
- 📂 读取STL文件（包含一个或多个牙冠）
- 🔍 自动识别和分离不同的牙冠
- 📍 找到每个牙冠在z方向的最低点
- 📊 提供详细的几何统计信息
- 🎨 可选的3D可视化显示
- 💾 保存分析结果到文件

## 🚀 快速开始

### 1. 最简单的使用方式

```bash
python3 crown_lowest_point_finder.py your_crown_file.stl
```

这将输出每个牙冠的最低点坐标，例如：
```
牙冠 1 的最低点: (12.345, -3.456, 1.234)
牙冠 2 的最低点: (25.678, -1.234, 0.987)
```

### 2. 保存结果到文件

```bash
python3 crown_lowest_point_finder.py your_crown_file.stl -o results.txt
```

### 3. 显示3D可视化

```bash
python3 crown_lowest_point_finder.py your_crown_file.stl -v
```

在3D窗口中：
- 不同牙冠会显示为不同颜色
- 红色小球标记最低点位置
- 可以用鼠标旋转、缩放视图

### 4. 完整命令选项

```bash
python3 crown_lowest_point_finder.py your_crown_file.stl -o results.txt -v
```

## 🛠️ 编程方式使用

如果你想在自己的Python代码中使用这个功能：

```python
from crown_lowest_point_finder import CrownLowestPointFinder

# 创建查找器
finder = CrownLowestPointFinder()

# 加载STL文件
if finder.load_stl_file("your_file.stl"):
    # 分离不同牙冠
    num_crowns = finder.separate_connected_components()
    
    # 找到最低点
    lowest_points = finder.find_all_lowest_points()
    
    # 使用结果
    for i, point in enumerate(lowest_points):
        print(f"牙冠 {i+1}: x={point[0]:.3f}, y={point[1]:.3f}, z={point[2]:.3f}")
```

## 📋 输出格式详解

### 控制台输出示例：
```
成功加载STL文件: crown_model.stl
点数: 15,234
三角面数: 30,468
找到 3 个连接组件（牙冠）

牙冠 1 的最低点: (12.345, -3.456, 1.234)
牙冠 2 的最低点: (25.678, -1.234, 0.987)
牙冠 3 的最低点: (38.901, 2.345, 2.123)

==================================================
分析结果:
==================================================
牙冠 1:
  点数: 5,078
  三角面数: 10,156
  尺寸: 8.5 x 7.2 x 6.1
  最低点: (12.345, -3.456, 1.234)

牙冠 2:
  点数: 4,892
  三角面数: 9,784
  尺寸: 9.1 x 8.3 x 5.8
  最低点: (25.678, -1.234, 0.987)

牙冠 3:
  点数: 5,264
  三角面数: 10,528
  尺寸: 7.8 x 6.9 x 6.4
  最低点: (38.901, 2.345, 2.123)
```

### 保存的文件格式：
```
牙冠最低点分析结果
==================================================

牙冠 1:
  点数: 5078
  三角面数: 10156
  边界框:
    X: 8.123 ~ 16.623 (大小: 8.500)
    Y: -7.056 ~ -0.144 (大小: 7.200)
    Z: 1.234 ~ 7.334 (大小: 6.100)
  最低点坐标: (12.345, -3.456, 1.234)

牙冠 2:
  ...
```

## 🔧 技术原理

### 工作流程：
1. **STL文件解析**: 使用VTK库读取STL文件的几何数据
2. **连通性分析**: 使用ConnectivityFilter自动分离不同的连接组件
3. **最低点查找**: 遍历每个组件的所有顶点，找到z坐标最小的点
4. **统计计算**: 计算边界框、尺寸等几何属性
5. **结果输出**: 格式化输出结果和可选的可视化

### 坐标系统：
- 使用STL文件中的原始坐标系统
- Z轴向上为正方向
- 最低点是z坐标值最小的点

### 牙冠分离原理：
- 基于几何连通性自动分离
- 如果两个牙冠在几何上连接，会被识别为一个组件
- 需要确保不同牙冠之间没有几何连接

## ❓ 常见问题

### Q: 为什么只识别出1个牙冠，但我的STL文件包含多个？
A: 可能的原因：
- 多个牙冠在几何上是连接的，需要在建模软件中分离
- STL文件中的牙冠共享顶点或边
- 可以在3D可视化中检查几何结构

### Q: 最低点位置看起来不对？
A: 检查：
- STL文件的坐标系统和单位
- Z轴方向是否正确（向上为正）
- 模型是否有变形或错误的几何

### Q: 处理大文件很慢？
A: 优化建议：
- 对于超大STL文件，考虑先进行网格简化
- 确保有足够的内存
- 可以关闭可视化功能以提高速度

### Q: 可视化窗口无法显示？
A: 可能的解决方案：
- 确保系统支持OpenGL
- 在远程服务器上可能需要X11转发
- 使用 `--no-points` 参数只显示模型不显示最低点

## 🔄 其他库的替代方案

如果VTK不可用，你也可以考虑这些库：

### 1. 使用Trimesh
```python
import trimesh
import numpy as np

# 加载STL文件
mesh = trimesh.load('your_file.stl')

# 如果有多个组件
if isinstance(mesh, trimesh.Scene):
    components = mesh.dump()
else:
    components = [mesh]

# 找到每个组件的最低点
for i, component in enumerate(components):
    vertices = component.vertices
    min_z_idx = np.argmin(vertices[:, 2])
    lowest_point = vertices[min_z_idx]
    print(f"组件 {i+1} 最低点: {lowest_point}")
```

### 2. 使用Open3D
```python
import open3d as o3d
import numpy as np

# 加载STL文件
mesh = o3d.io.read_triangle_mesh("your_file.stl")

# 获取顶点
vertices = np.asarray(mesh.vertices)

# 找到最低点
min_z_idx = np.argmin(vertices[:, 2])
lowest_point = vertices[min_z_idx]
print(f"最低点: {lowest_point}")
```

### 3. 使用PyMeshLab
```python
import pymeshlab

# 创建MeshSet
ms = pymeshlab.MeshSet()

# 加载STL文件
ms.load_new_mesh("your_file.stl")

# 分离连接组件
ms.compute_selection_by_small_disconnected_components_per_face()

# 获取顶点信息
vertices = ms.current_mesh().vertex_matrix()
min_z_idx = np.argmin(vertices[:, 2])
lowest_point = vertices[min_z_idx]
print(f"最低点: {lowest_point}")
```

## 🎯 总结

这个工具提供了一个完整的解决方案来分析STL文件中牙冠的最低点。主要优势：

- ✅ 基于成熟的VTK库，处理稳定可靠
- ✅ 自动识别多个牙冠，无需手动分离
- ✅ 提供详细的几何统计信息
- ✅ 支持3D可视化验证结果
- ✅ 既可命令行使用，也可编程调用
- ✅ 完整的错误处理和用户友好的输出

对于牙科相关的3D模型分析，这个工具应该能满足你的需求。如果有特殊要求，也可以基于提供的代码进行定制开发。