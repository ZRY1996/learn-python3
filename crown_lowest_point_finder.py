#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
STL文件中牙冠最低点查找器
使用VTK库处理STL文件，找到每个牙冠在z方向的最低点
"""

import vtk
import numpy as np
from typing import List, Tuple, Dict
import argparse
import os


class CrownLowestPointFinder:
    """牙冠最低点查找器类"""
    
    def __init__(self):
        self.polydata = None
        self.connected_components = []
        self.lowest_points = []
    
    def load_stl_file(self, file_path: str) -> bool:
        """
        加载STL文件
        
        Args:
            file_path: STL文件路径
            
        Returns:
            bool: 加载是否成功
        """
        if not os.path.exists(file_path):
            print(f"错误: 文件 {file_path} 不存在")
            return False
        
        # 创建STL读取器
        reader = vtk.vtkSTLReader()
        reader.SetFileName(file_path)
        reader.Update()
        
        self.polydata = reader.GetOutput()
        
        if self.polydata.GetNumberOfPoints() == 0:
            print("错误: STL文件为空或无法读取")
            return False
        
        print(f"成功加载STL文件: {file_path}")
        print(f"点数: {self.polydata.GetNumberOfPoints()}")
        print(f"三角面数: {self.polydata.GetNumberOfCells()}")
        
        return True
    
    def separate_connected_components(self) -> int:
        """
        分离连接的组件（不同的牙冠）
        
        Returns:
            int: 找到的组件数量
        """
        if self.polydata is None:
            print("错误: 请先加载STL文件")
            return 0
        
        # 使用连通性过滤器分离不同的组件
        connectivity_filter = vtk.vtkConnectivityFilter()
        connectivity_filter.SetInputData(self.polydata)
        connectivity_filter.SetExtractionModeToAllRegions()
        connectivity_filter.ColorRegionsOn()
        connectivity_filter.Update()
        
        # 获取组件数量
        num_components = connectivity_filter.GetNumberOfExtractedRegions()
        print(f"找到 {num_components} 个连接组件（牙冠）")
        
        # 分别提取每个组件
        self.connected_components = []
        for i in range(num_components):
            # 创建新的连通性过滤器来提取单个组件
            single_component = vtk.vtkConnectivityFilter()
            single_component.SetInputData(self.polydata)
            single_component.SetExtractionModeToSpecifiedRegions()
            single_component.AddSpecifiedRegion(i)
            single_component.Update()
            
            self.connected_components.append(single_component.GetOutput())
        
        return num_components
    
    def find_lowest_point_for_component(self, component_polydata) -> Tuple[float, float, float]:
        """
        为单个组件找到z方向的最低点
        
        Args:
            component_polydata: VTK PolyData对象
            
        Returns:
            Tuple[float, float, float]: 最低点的(x, y, z)坐标
        """
        points = component_polydata.GetPoints()
        num_points = points.GetNumberOfPoints()
        
        if num_points == 0:
            return (0.0, 0.0, 0.0)
        
        # 找到z坐标最小的点
        min_z = float('inf')
        lowest_point = (0.0, 0.0, 0.0)
        
        for i in range(num_points):
            point = points.GetPoint(i)
            if point[2] < min_z:
                min_z = point[2]
                lowest_point = point
        
        return lowest_point
    
    def find_all_lowest_points(self) -> List[Tuple[float, float, float]]:
        """
        找到所有牙冠的最低点
        
        Returns:
            List[Tuple[float, float, float]]: 所有最低点的坐标列表
        """
        if not self.connected_components:
            print("错误: 请先分离连接组件")
            return []
        
        self.lowest_points = []
        
        for i, component in enumerate(self.connected_components):
            lowest_point = self.find_lowest_point_for_component(component)
            self.lowest_points.append(lowest_point)
            print(f"牙冠 {i+1} 的最低点: ({lowest_point[0]:.3f}, {lowest_point[1]:.3f}, {lowest_point[2]:.3f})")
        
        return self.lowest_points
    
    def get_component_statistics(self) -> List[Dict]:
        """
        获取每个组件的统计信息
        
        Returns:
            List[Dict]: 包含每个组件统计信息的字典列表
        """
        statistics = []
        
        for i, component in enumerate(self.connected_components):
            points = component.GetPoints()
            num_points = points.GetNumberOfPoints()
            num_cells = component.GetNumberOfCells()
            
            # 计算边界框
            bounds = component.GetBounds()
            
            stats = {
                'component_id': i + 1,
                'num_points': num_points,
                'num_triangles': num_cells,
                'bounds': {
                    'x_min': bounds[0], 'x_max': bounds[1],
                    'y_min': bounds[2], 'y_max': bounds[3],
                    'z_min': bounds[4], 'z_max': bounds[5]
                },
                'size': {
                    'x': bounds[1] - bounds[0],
                    'y': bounds[3] - bounds[2],
                    'z': bounds[5] - bounds[4]
                }
            }
            
            if i < len(self.lowest_points):
                stats['lowest_point'] = self.lowest_points[i]
            
            statistics.append(stats)
        
        return statistics
    
    def visualize_results(self, show_lowest_points: bool = True):
        """
        可视化结果
        
        Args:
            show_lowest_points: 是否显示最低点
        """
        if self.polydata is None:
            print("错误: 没有数据可视化")
            return
        
        # 创建渲染器
        renderer = vtk.vtkRenderer()
        render_window = vtk.vtkRenderWindow()
        render_window.AddRenderer(renderer)
        interactor = vtk.vtkRenderWindowInteractor()
        interactor.SetRenderWindow(render_window)
        
        # 为每个组件创建不同颜色的actor
        colors = [
            (1.0, 0.0, 0.0),  # 红色
            (0.0, 1.0, 0.0),  # 绿色
            (0.0, 0.0, 1.0),  # 蓝色
            (1.0, 1.0, 0.0),  # 黄色
            (1.0, 0.0, 1.0),  # 洋红
            (0.0, 1.0, 1.0),  # 青色
        ]
        
        for i, component in enumerate(self.connected_components):
            # 创建mapper
            mapper = vtk.vtkPolyDataMapper()
            mapper.SetInputData(component)
            
            # 创建actor
            actor = vtk.vtkActor()
            actor.SetMapper(mapper)
            
            # 设置颜色
            color = colors[i % len(colors)]
            actor.GetProperty().SetColor(color)
            actor.GetProperty().SetOpacity(0.8)
            
            renderer.AddActor(actor)
        
        # 如果需要，显示最低点
        if show_lowest_points and self.lowest_points:
            for i, point in enumerate(self.lowest_points):
                # 创建球体表示最低点
                sphere = vtk.vtkSphereSource()
                sphere.SetCenter(point)
                sphere.SetRadius(0.5)  # 可以根据模型大小调整
                sphere.Update()
                
                mapper = vtk.vtkPolyDataMapper()
                mapper.SetInputConnection(sphere.GetOutputPort())
                
                actor = vtk.vtkActor()
                actor.SetMapper(mapper)
                actor.GetProperty().SetColor(1.0, 0.0, 0.0)  # 红色球体
                
                renderer.AddActor(actor)
        
        # 设置相机和渲染
        renderer.SetBackground(0.1, 0.1, 0.2)  # 深蓝色背景
        renderer.ResetCamera()
        
        render_window.SetSize(800, 600)
        render_window.SetWindowName("牙冠最低点可视化")
        render_window.Render()
        
        # 开始交互
        interactor.Start()
    
    def save_results_to_file(self, output_path: str):
        """
        将结果保存到文件
        
        Args:
            output_path: 输出文件路径
        """
        statistics = self.get_component_statistics()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("牙冠最低点分析结果\n")
            f.write("=" * 50 + "\n\n")
            
            for stats in statistics:
                f.write(f"牙冠 {stats['component_id']}:\n")
                f.write(f"  点数: {stats['num_points']}\n")
                f.write(f"  三角面数: {stats['num_triangles']}\n")
                f.write(f"  边界框:\n")
                f.write(f"    X: {stats['bounds']['x_min']:.3f} ~ {stats['bounds']['x_max']:.3f} (大小: {stats['size']['x']:.3f})\n")
                f.write(f"    Y: {stats['bounds']['y_min']:.3f} ~ {stats['bounds']['y_max']:.3f} (大小: {stats['size']['y']:.3f})\n")
                f.write(f"    Z: {stats['bounds']['z_min']:.3f} ~ {stats['bounds']['z_max']:.3f} (大小: {stats['size']['z']:.3f})\n")
                
                if 'lowest_point' in stats:
                    lp = stats['lowest_point']
                    f.write(f"  最低点坐标: ({lp[0]:.3f}, {lp[1]:.3f}, {lp[2]:.3f})\n")
                
                f.write("\n")
        
        print(f"结果已保存到: {output_path}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="STL文件中牙冠最低点查找器")
    parser.add_argument("stl_file", help="输入的STL文件路径")
    parser.add_argument("-o", "--output", help="输出结果文件路径", default="crown_analysis_results.txt")
    parser.add_argument("-v", "--visualize", action="store_true", help="显示3D可视化")
    parser.add_argument("--no-points", action="store_true", help="在可视化中不显示最低点")
    
    args = parser.parse_args()
    
    # 创建查找器实例
    finder = CrownLowestPointFinder()
    
    # 加载STL文件
    if not finder.load_stl_file(args.stl_file):
        return 1
    
    # 分离连接组件
    num_components = finder.separate_connected_components()
    if num_components == 0:
        print("错误: 未找到任何连接组件")
        return 1
    
    # 找到所有最低点
    lowest_points = finder.find_all_lowest_points()
    
    # 显示统计信息
    print("\n" + "="*50)
    print("分析结果:")
    print("="*50)
    
    statistics = finder.get_component_statistics()
    for stats in statistics:
        print(f"牙冠 {stats['component_id']}:")
        print(f"  点数: {stats['num_points']}")
        print(f"  三角面数: {stats['num_triangles']}")
        print(f"  尺寸: {stats['size']['x']:.1f} x {stats['size']['y']:.1f} x {stats['size']['z']:.1f}")
        if 'lowest_point' in stats:
            lp = stats['lowest_point']
            print(f"  最低点: ({lp[0]:.3f}, {lp[1]:.3f}, {lp[2]:.3f})")
        print()
    
    # 保存结果
    finder.save_results_to_file(args.output)
    
    # 可视化（如果需要）
    if args.visualize:
        finder.visualize_results(show_lowest_points=not args.no_points)
    
    return 0


if __name__ == "__main__":
    exit(main())