#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：创建简单的测试用例来验证牙冠最低点查找功能
"""

import vtk
import numpy as np
import os
from crown_lowest_point_finder import CrownLowestPointFinder


def create_test_stl_file(filename: str = "test_crowns.stl"):
    """
    创建一个包含两个简单牙冠形状的测试STL文件
    
    Args:
        filename: 输出文件名
    """
    print(f"创建测试STL文件: {filename}")
    
    # 创建组合的几何体
    append_filter = vtk.vtkAppendPolyData()
    
    # 创建第一个牙冠（圆柱体）
    cylinder1 = vtk.vtkCylinderSource()
    cylinder1.SetCenter(0, 0, 5)  # 中心在z=5
    cylinder1.SetRadius(2)
    cylinder1.SetHeight(4)
    cylinder1.SetResolution(20)
    cylinder1.Update()
    
    append_filter.AddInputData(cylinder1.GetOutput())
    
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
    writer.SetFileName(filename)
    writer.SetInputData(append_filter.GetOutput())
    writer.Write()
    
    print(f"测试STL文件已创建: {filename}")
    print(f"包含2个几何体:")
    print(f"  - 圆柱体: 中心(0, 0, 5), 最低点应该在z=3附近")
    print(f"  - 球体: 中心(8, 0, 4), 最低点应该在z=1.5附近")
    
    return filename


def test_crown_finder():
    """测试牙冠查找器功能"""
    
    print("=== 牙冠最低点查找器测试 ===\n")
    
    # 创建测试STL文件
    test_file = create_test_stl_file("test_crowns.stl")
    
    if not os.path.exists(test_file):
        print("错误: 无法创建测试文件")
        return False
    
    # 创建查找器并测试
    finder = CrownLowestPointFinder()
    
    print(f"\n1. 加载STL文件测试...")
    if not finder.load_stl_file(test_file):
        print("❌ 加载STL文件失败")
        return False
    print("✅ STL文件加载成功")
    
    print(f"\n2. 分离连接组件测试...")
    num_components = finder.separate_connected_components()
    if num_components != 2:
        print(f"❌ 期望找到2个组件，实际找到{num_components}个")
        return False
    print("✅ 成功分离出2个连接组件")
    
    print(f"\n3. 查找最低点测试...")
    lowest_points = finder.find_all_lowest_points()
    if len(lowest_points) != 2:
        print(f"❌ 期望找到2个最低点，实际找到{len(lowest_points)}个")
        return False
    print("✅ 成功找到所有最低点")
    
    print(f"\n4. 验证结果...")
    expected_z_values = [3.0, 1.5]  # 大概的期望z值
    tolerance = 0.5  # 容差
    
    for i, (point, expected_z) in enumerate(zip(lowest_points, expected_z_values)):
        actual_z = point[2]
        if abs(actual_z - expected_z) > tolerance:
            print(f"❌ 组件{i+1}的最低点z值不符合期望: 实际={actual_z:.3f}, 期望≈{expected_z:.3f}")
            return False
        print(f"✅ 组件{i+1}最低点验证通过: z={actual_z:.3f}")
    
    print(f"\n5. 统计信息测试...")
    statistics = finder.get_component_statistics()
    if len(statistics) != 2:
        print(f"❌ 统计信息数量不正确")
        return False
    print("✅ 统计信息生成成功")
    
    # 显示详细结果
    print(f"\n=== 测试结果详情 ===")
    for i, stats in enumerate(statistics):
        print(f"组件 {i+1}:")
        print(f"  点数: {stats['num_points']}")
        print(f"  三角面数: {stats['num_triangles']}")
        lp = stats['lowest_point']
        print(f"  最低点: ({lp[0]:.3f}, {lp[1]:.3f}, {lp[2]:.3f})")
        print(f"  尺寸: {stats['size']['x']:.1f} x {stats['size']['y']:.1f} x {stats['size']['z']:.1f}")
    
    print(f"\n6. 保存结果测试...")
    output_file = "test_results.txt"
    finder.save_results_to_file(output_file)
    if os.path.exists(output_file):
        print("✅ 结果文件保存成功")
    else:
        print("❌ 结果文件保存失败")
        return False
    
    print(f"\n🎉 所有测试通过！")
    
    # 询问是否要查看可视化
    print(f"\n是否要查看3D可视化? (y/n): ", end="")
    try:
        choice = input().lower().strip()
        if choice in ['y', 'yes', '是']:
            print("启动可视化...")
            finder.visualize_results(show_lowest_points=True)
    except:
        print("跳过可视化")
    
    # 清理测试文件
    try:
        os.remove(test_file)
        os.remove(output_file)
        print(f"\n🧹 测试文件已清理")
    except:
        pass
    
    return True


def performance_test():
    """性能测试"""
    print("\n=== 性能测试 ===")
    
    import time
    
    # 创建更复杂的测试文件
    print("创建复杂测试文件...")
    
    append_filter = vtk.vtkAppendPolyData()
    
    # 创建多个几何体
    for i in range(5):
        sphere = vtk.vtkSphereSource()
        sphere.SetCenter(i*10, 0, i*2)
        sphere.SetRadius(3)
        sphere.SetPhiResolution(30)
        sphere.SetThetaResolution(30)
        sphere.Update()
        append_filter.AddInputData(sphere.GetOutput())
    
    append_filter.Update()
    
    writer = vtk.vtkSTLWriter()
    writer.SetFileName("performance_test.stl")
    writer.SetInputData(append_filter.GetOutput())
    writer.Write()
    
    # 测试性能
    finder = CrownLowestPointFinder()
    
    start_time = time.time()
    finder.load_stl_file("performance_test.stl")
    load_time = time.time() - start_time
    
    start_time = time.time()
    num_components = finder.separate_connected_components()
    separation_time = time.time() - start_time
    
    start_time = time.time()
    lowest_points = finder.find_all_lowest_points()
    finding_time = time.time() - start_time
    
    print(f"性能测试结果:")
    print(f"  文件加载时间: {load_time:.3f}秒")
    print(f"  组件分离时间: {separation_time:.3f}秒")
    print(f"  最低点查找时间: {finding_time:.3f}秒")
    print(f"  总处理时间: {load_time + separation_time + finding_time:.3f}秒")
    print(f"  找到组件数: {num_components}")
    
    # 清理
    try:
        os.remove("performance_test.stl")
    except:
        pass


if __name__ == "__main__":
    print("选择测试类型:")
    print("1. 基本功能测试")
    print("2. 性能测试")
    print("3. 全部测试")
    
    try:
        choice = input("请输入选择 (1, 2, 或 3): ").strip()
        
        if choice == "1":
            test_crown_finder()
        elif choice == "2":
            performance_test()
        elif choice == "3":
            test_crown_finder()
            performance_test()
        else:
            print("无效选择，运行基本功能测试")
            test_crown_finder()
            
    except KeyboardInterrupt:
        print("\n测试已中断")