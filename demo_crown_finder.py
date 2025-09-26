#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单演示脚本：创建测试数据并演示牙冠最低点查找功能
"""

import vtk
import numpy as np
from crown_lowest_point_finder import CrownLowestPointFinder


def create_demo_stl():
    """创建一个包含两个简单牙冠的演示STL文件"""
    print("正在创建演示STL文件...")
    
    # 创建组合的几何体
    append_filter = vtk.vtkAppendPolyData()
    
    # 创建第一个牙冠（圆柱体）
    cylinder = vtk.vtkCylinderSource()
    cylinder.SetCenter(0, 0, 5)  # 中心在z=5
    cylinder.SetRadius(2)
    cylinder.SetHeight(4)
    cylinder.SetResolution(20)
    cylinder.Update()
    
    append_filter.AddInputData(cylinder.GetOutput())
    
    # 创建第二个牙冠（球体，位置稍远）
    sphere = vtk.vtkSphereSource()
    sphere.SetCenter(8, 0, 4)  # 中心在z=4
    sphere.SetRadius(2.5)
    sphere.SetPhiResolution(15)
    sphere.SetThetaResolution(15)
    sphere.Update()
    
    append_filter.AddInputData(sphere.GetOutput())
    
    # 合并几何体
    append_filter.Update()
    
    # 写入STL文件
    writer = vtk.vtkSTLWriter()
    writer.SetFileName("demo_crowns.stl")
    writer.SetInputData(append_filter.GetOutput())
    writer.Write()
    
    print("演示STL文件已创建: demo_crowns.stl")
    return "demo_crowns.stl"


def main():
    """主函数"""
    print("=== 牙冠最低点查找器演示 ===\n")
    
    # 创建演示STL文件
    stl_file = create_demo_stl()
    
    # 创建查找器并测试
    finder = CrownLowestPointFinder()
    
    print(f"\n1. 加载STL文件...")
    if not finder.load_stl_file(stl_file):
        print("❌ 加载STL文件失败")
        return False
    print("✅ STL文件加载成功")
    
    print(f"\n2. 分离连接组件...")
    num_components = finder.separate_connected_components()
    print(f"✅ 成功分离出 {num_components} 个连接组件（牙冠）")
    
    print(f"\n3. 查找最低点...")
    lowest_points = finder.find_all_lowest_points()
    print(f"✅ 成功找到 {len(lowest_points)} 个最低点")
    
    print(f"\n4. 生成详细统计信息...")
    statistics = finder.get_component_statistics()
    
    print(f"\n=== 分析结果 ===")
    for i, stats in enumerate(statistics):
        print(f"\n牙冠 {stats['component_id']}:")
        print(f"  几何信息:")
        print(f"    - 顶点数: {stats['num_points']:,}")
        print(f"    - 三角面数: {stats['num_triangles']:,}")
        print(f"    - 尺寸 (长x宽x高): {stats['size']['x']:.2f} x {stats['size']['y']:.2f} x {stats['size']['z']:.2f}")
        
        print(f"  边界框:")
        print(f"    - X轴: {stats['bounds']['x_min']:.3f} ~ {stats['bounds']['x_max']:.3f}")
        print(f"    - Y轴: {stats['bounds']['y_min']:.3f} ~ {stats['bounds']['y_max']:.3f}")
        print(f"    - Z轴: {stats['bounds']['z_min']:.3f} ~ {stats['bounds']['z_max']:.3f}")
        
        if 'lowest_point' in stats:
            lp = stats['lowest_point']
            print(f"  🎯 最低点坐标: ({lp[0]:.3f}, {lp[1]:.3f}, {lp[2]:.3f})")
    
    print(f"\n5. 保存结果...")
    output_file = "demo_results.txt"
    finder.save_results_to_file(output_file)
    print(f"✅ 结果已保存到: {output_file}")
    
    print(f"\n🎉 演示完成！")
    print(f"\n📝 使用说明:")
    print(f"  - 对于你自己的STL文件，只需运行：")
    print(f"    python3 crown_lowest_point_finder.py your_file.stl")
    print(f"  - 如需可视化，添加 -v 参数：")
    print(f"    python3 crown_lowest_point_finder.py your_file.stl -v")
    
    # 清理演示文件
    import os
    try:
        os.remove(stl_file)
        os.remove(output_file)
        print(f"\n🧹 演示文件已清理")
    except:
        pass
    
    return True


if __name__ == "__main__":
    main()