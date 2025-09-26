# STL牙冠最低点查找器

这是一个使用Python和VTK库来分析STL文件中牙冠模型并找到每个牙冠在z方向最低点的工具。

## 功能特点

- 🦷 **多牙冠支持**: 自动识别和分离STL文件中的多个牙冠
- 📍 **精确定位**: 找到每个牙冠在z方向的最低点坐标
- 📊 **详细统计**: 提供每个牙冠的几何统计信息（点数、三角面数、边界框等）
- 🎨 **3D可视化**: 支持3D可视化显示结果
- 💾 **结果保存**: 将分析结果保存到文本文件
- ⚡ **高性能**: 基于VTK库，处理速度快

## 安装依赖

```bash
pip install -r requirements.txt
```

或者手动安装：

```bash
pip install vtk>=9.0.0 numpy>=1.20.0
```

## 使用方法

### 1. 命令行使用

```bash
# 基本使用
python crown_lowest_point_finder.py your_crown_file.stl

# 保存结果到指定文件
python crown_lowest_point_finder.py your_crown_file.stl -o results.txt

# 显示3D可视化
python crown_lowest_point_finder.py your_crown_file.stl -v

# 可视化时不显示最低点标记
python crown_lowest_point_finder.py your_crown_file.stl -v --no-points
```

### 2. Python编程使用

```python
from crown_lowest_point_finder import CrownLowestPointFinder

# 创建查找器实例
finder = CrownLowestPointFinder()

# 加载STL文件
if finder.load_stl_file("your_crown_file.stl"):
    # 分离不同的牙冠
    num_crowns = finder.separate_connected_components()
    print(f"找到 {num_crowns} 个牙冠")
    
    # 找到每个牙冠的最低点
    lowest_points = finder.find_all_lowest_points()
    
    # 获取详细统计信息
    statistics = finder.get_component_statistics()
    
    # 保存结果
    finder.save_results_to_file("results.txt")
    
    # 可视化（可选）
    finder.visualize_results(show_lowest_points=True)
```

## 输出格式

程序会输出每个牙冠的以下信息：

- **几何信息**: 顶点数、三角面数
- **尺寸信息**: 长、宽、高
- **边界框**: X、Y、Z轴的最小值和最大值
- **最低点坐标**: (x, y, z)坐标

示例输出：
```
牙冠 1:
  点数: 2,486
  三角面数: 4,968
  尺寸: 8.5 x 7.2 x 6.1
  最低点: (12.345, -3.456, 1.234)

牙冠 2:
  点数: 3,124
  三角面数: 6,244
  尺寸: 9.1 x 8.3 x 5.8
  最低点: (25.678, -1.234, 0.987)
```

## 工作原理

1. **STL文件加载**: 使用VTK的STLReader读取STL文件
2. **连通性分析**: 使用VTK的ConnectivityFilter分离不同的连接组件（牙冠）
3. **最低点查找**: 遍历每个组件的所有顶点，找到z坐标最小的点
4. **统计分析**: 计算每个组件的边界框、尺寸等统计信息
5. **结果输出**: 显示结果并可选择保存到文件或可视化

## 测试

运行测试脚本验证功能：

```bash
# 运行基本功能测试
python test_crown_finder.py

# 或者直接运行特定测试
python test_crown_finder.py
# 然后选择: 1 (基本功能测试), 2 (性能测试), 或 3 (全部测试)
```

测试脚本会：
- 创建包含两个几何体的测试STL文件
- 验证组件分离功能
- 验证最低点查找的准确性
- 测试统计信息生成
- 可选显示3D可视化

## 示例使用

查看 `example_usage.py` 文件了解详细的使用示例。

## 技术细节

### 支持的文件格式
- STL (ASCII和Binary格式)

### 坐标系统
- 使用STL文件中的原始坐标系统
- Z轴向上为正方向
- 最低点是z坐标最小的点

### 性能优化
- 使用VTK的高效数据结构
- 连通性分析使用优化的算法
- 支持大型STL文件处理

## 故障排除

### 常见问题

1. **无法找到牙冠**: 
   - 检查STL文件是否包含有效的几何体
   - 确认不同牙冠之间没有连接（如果连接需要手动分离）

2. **最低点位置不准确**:
   - 检查STL文件的坐标系统
   - 确认z轴方向是否正确

3. **性能问题**:
   - 对于非常大的STL文件，处理可能需要较长时间
   - 考虑使用网格简化预处理

4. **可视化问题**:
   - 确保系统支持OpenGL
   - 在远程服务器上可能无法显示3D窗口

### 错误信息

- `错误: 文件 xxx 不存在`: 检查文件路径
- `错误: STL文件为空或无法读取`: 检查文件格式和完整性
- `错误: 未找到任何连接组件`: STL文件可能损坏或为空

## 依赖库版本

- **VTK**: >=9.0.0 (3D图形处理)
- **NumPy**: >=1.20.0 (数值计算)

## 许可证

此工具仅供学习和研究使用。

## 贡献

欢迎提交Issue和Pull Request来改进这个工具。

## 更新日志

- v1.0.0: 初始版本，支持基本的牙冠最低点查找功能