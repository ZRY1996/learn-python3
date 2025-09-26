#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用示例：演示如何使用CrownLowestPointFinder类
"""

from crown_lowest_point_finder import CrownLowestPointFinder


def example_usage():
    """使用示例"""
    
    # 创建查找器实例
    finder = CrownLowestPointFinder()
    
    # 假设你有一个STL文件路径
    stl_file_path = "your_crown_file.stl"  # 替换为你的STL文件路径
    
    print("=== 牙冠最低点查找示例 ===")
    print(f"分析文件: {stl_file_path}")
    
    # 步骤1: 加载STL文件
    if not finder.load_stl_file(stl_file_path):
        print("无法加载STL文件，请检查文件路径")
        return
    
    # 步骤2: 分离不同的牙冠（连接组件）
    num_components = finder.separate_connected_components()
    print(f"\n找到 {num_components} 个牙冠")
    
    # 步骤3: 找到每个牙冠的最低点
    lowest_points = finder.find_all_lowest_points()
    
    # 步骤4: 获取详细统计信息
    statistics = finder.get_component_statistics()
    
    print("\n=== 详细分析结果 ===")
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
            print(f"  最低点坐标: ({lp[0]:.3f}, {lp[1]:.3f}, {lp[2]:.3f})")
    
    # 步骤5: 保存结果到文件
    output_file = "crown_analysis_results.txt"
    finder.save_results_to_file(output_file)
    print(f"\n结果已保存到: {output_file}")
    
    # 步骤6: 可视化（可选）
    print("\n是否要显示3D可视化? (y/n): ", end="")
    try:
        choice = input().lower().strip()
        if choice in ['y', 'yes', '是']:
            print("正在启动3D可视化...")
            finder.visualize_results(show_lowest_points=True)
    except:
        print("跳过可视化")


def programmatic_usage_example():
    """编程方式使用示例"""
    
    finder = CrownLowestPointFinder()
    
    # 假设STL文件路径
    stl_file = "example.stl"
    
    # 处理流程
    if finder.load_stl_file(stl_file):
        num_crowns = finder.separate_connected_components()
        lowest_points = finder.find_all_lowest_points()
        
        # 直接使用结果
        for i, point in enumerate(lowest_points):
            print(f"牙冠 {i+1} 最低点: x={point[0]:.3f}, y={point[1]:.3f}, z={point[2]:.3f}")
            
            # 你可以在这里添加你的处理逻辑
            # 比如：计算距离、保存到数据库、进一步分析等


if __name__ == "__main__":
    print("请选择运行模式:")
    print("1. 交互式示例")
    print("2. 编程示例")
    
    try:
        choice = input("请输入选择 (1 或 2): ").strip()
        
        if choice == "1":
            example_usage()
        elif choice == "2":
            programmatic_usage_example()
        else:
            print("无效选择")
    except KeyboardInterrupt:
        print("\n程序已退出")