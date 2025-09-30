#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
3D模型投影工具 - 将3D模型在不同Z高度投影到XOY平面
支持STL、PLY和OBJ格式的3D模型
功能特性：
- 按指定距离间隔进行投影（默认0.05mm）
- 基于连通性检测局部最低点：如果当前层的区域与上一层的所有区域都不连通，则为局部最低点
- 输出局部最低点区域的详细坐标信息
- 计算每次投影中的连通域数量
"""

import os
import sys
import vtk
import argparse
import numpy as np
from vtk.util.numpy_support import vtk_to_numpy


class ModelProjector:
    def __init__(self, input_file, output_dir="./projections", projection_interval=0.05):
        """
        初始化模型投影器
        
        参数:
            input_file: 输入的3D模型文件路径 (STL, PLY, OBJ格式)
            output_dir: 输出投影图像的目录
            projection_interval: 投影间隔距离，单位mm (默认: 0.05mm)
        """
        self.input_file = input_file
        self.output_dir = output_dir
        self.projection_interval = projection_interval
        self.model = None
        self.bounds = None
        self.previous_projection_regions = None
        
        # 创建输出目录
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        # 根据文件扩展名选择合适的读取器
        file_ext = os.path.splitext(input_file)[1].lower()
        
        if file_ext == '.stl':
            reader = vtk.vtkSTLReader()
        elif file_ext == '.ply':
            reader = vtk.vtkPLYReader()
        elif file_ext == '.obj':
            reader = vtk.vtkOBJReader()
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}. 请使用STL, PLY或OBJ格式")
            
        reader.SetFileName(input_file)
        reader.Update()
        
        # 存储模型数据
        self.model = reader.GetOutput()
        self.bounds = self.model.GetBounds()
        
        print(f"模型已加载: {os.path.basename(input_file)}")
        print(f"模型边界: X[{self.bounds[0]:.2f}, {self.bounds[1]:.2f}], "
              f"Y[{self.bounds[2]:.2f}, {self.bounds[3]:.2f}], "
              f"Z[{self.bounds[4]:.2f}, {self.bounds[5]:.2f}]")
    
    def get_projection_heights(self):
        """
        计算投影的Z高度位置
        从Z轴最低点开始，每隔指定间隔距离生成一个投影
        
        返回:
            包含投影高度的列表
        """
        z_min = self.bounds[4]
        z_max = self.bounds[5]
        z_height = z_max - z_min
        
        # 根据投影间隔计算投影位置
        num_projections = int(z_height / self.projection_interval) + 1
        heights = [z_min + (i * self.projection_interval) for i in range(num_projections)]
        
        # 确保包含最高点
        if heights[-1] < z_max:
            heights.append(z_max)
        
        print(f"投影间隔: {self.projection_interval}mm")
        print(f"将生成 {len(heights)} 个投影，Z高度范围: {z_min:.3f} 到 {z_max:.3f}")
        return heights
    
    def extract_projection_regions(self, cut_poly):
        """
        从切割后的多边形数据中提取连通区域的坐标
        
        参数:
            cut_poly: VTK切割后的多边形数据
            
        返回:
            包含各个连通区域坐标的列表
        """
        regions = []
        
        # 使用连通性过滤器分离各个连通区域
        connectivity_filter = vtk.vtkPolyDataConnectivityFilter()
        connectivity_filter.SetInputData(cut_poly)
        connectivity_filter.SetExtractionModeToSpecifiedRegions()
        
        # 首先获取总的连通区域数量
        connectivity_filter.SetExtractionModeToAllRegions()
        connectivity_filter.Update()
        num_regions = connectivity_filter.GetNumberOfExtractedRegions()
        
        # 逐个提取每个连通区域的坐标
        for region_id in range(num_regions):
            connectivity_filter.SetExtractionModeToSpecifiedRegions()
            connectivity_filter.InitializeSpecifiedRegionList()
            connectivity_filter.AddSpecifiedRegion(region_id)
            connectivity_filter.Update()
            
            region_poly = connectivity_filter.GetOutput()
            points = region_poly.GetPoints()
            
            if points and points.GetNumberOfPoints() > 0:
                # 提取点坐标
                region_coords = []
                for i in range(points.GetNumberOfPoints()):
                    point = points.GetPoint(i)
                    region_coords.append([point[0], point[1]])  # 只保留X,Y坐标
                
                if region_coords:
                    regions.append(region_coords)
        
        return regions
    
    def compare_projection_regions(self, current_regions, previous_regions):
        """
        比较当前投影区域与前一次投影区域，找出新增的区域（局部最低点）
        
        逻辑：按遍历顺序，如果当前层的区域与上一层的某个区域连通，
        则当前层的这个区域不是新增区域；如果当前层出现了与上一层
        所有区域都不连通的区域，则这个区域是新增区域（局部最低点）
        
        参数:
            current_regions: 当前投影的区域坐标列表
            previous_regions: 前一次投影的区域坐标列表
            
        返回:
            新增区域的坐标列表（局部最低点）
        """
        # 如果没有前一层，所有当前区域都是新增的（第一层的所有区域都是最低点）
        if previous_regions is None or len(previous_regions) == 0:
            return current_regions
        
        new_regions = []
        
        def regions_connected(current_region, previous_region):
            """
            判断两个区域是否连通
            使用边界框重叠 + 最近点距离的组合判断方法
            """
            if not current_region or not previous_region:
                return False
            
            # 1. 首先检查边界框是否重叠
            curr_x_coords = [p[0] for p in current_region]
            curr_y_coords = [p[1] for p in current_region]
            curr_x_min, curr_x_max = min(curr_x_coords), max(curr_x_coords)
            curr_y_min, curr_y_max = min(curr_y_coords), max(curr_y_coords)
            
            prev_x_coords = [p[0] for p in previous_region]
            prev_y_coords = [p[1] for p in previous_region]
            prev_x_min, prev_x_max = min(prev_x_coords), max(prev_x_coords)
            prev_y_min, prev_y_max = min(prev_y_coords), max(prev_y_coords)
            
            # 检查边界框是否有重叠
            x_overlap = not (curr_x_max < prev_x_min or prev_x_max < curr_x_min)
            y_overlap = not (curr_y_max < prev_y_min or prev_y_max < curr_y_min)
            
            if not (x_overlap and y_overlap):
                return False
            
            # 2. 如果边界框重叠，进一步检查最近点距离
            # 计算两个区域之间的最小距离
            min_distance = float('inf')
            
            # 为了提高效率，只检查部分点（或者所有点，如果区域不大）
            sample_size = min(20, len(current_region), len(previous_region))
            curr_sample = current_region[::max(1, len(current_region)//sample_size)]
            prev_sample = previous_region[::max(1, len(previous_region)//sample_size)]
            
            for curr_point in curr_sample:
                for prev_point in prev_sample:
                    distance = ((curr_point[0] - prev_point[0])**2 + 
                              (curr_point[1] - prev_point[1])**2)**0.5
                    min_distance = min(min_distance, distance)
                    
                    # 如果距离足够小，认为连通（阈值可以根据投影间隔调整）
                    if min_distance < self.projection_interval * 2:
                        return True
            
            # 如果最小距离小于投影间隔的2倍，认为连通
            return min_distance < self.projection_interval * 2
        
        # 遍历当前层的每个区域
        for i, current_region in enumerate(current_regions):
            is_connected_to_previous = False
            
            # 检查当前区域是否与上一层的任何区域连通
            for j, previous_region in enumerate(previous_regions):
                if regions_connected(current_region, previous_region):
                    is_connected_to_previous = True
                    break
            
            # 如果当前区域与上一层的所有区域都不连通，则为新增区域（局部最低点）
            if not is_connected_to_previous:
                new_regions.append(current_region)
        
        return new_regions
    
    def create_projection(self, z_height, index):
        """
        在指定Z高度创建模型的XOY平面投影
        
        参数:
            z_height: 投影平面的Z高度
            index: 投影索引（用于文件命名）
            
        返回:
            元组: (保存的图像文件路径, 投影区域坐标列表)
        """
        print(f"正在生成Z={z_height:.2f}处的投影...")
        
        # 创建一个平面用于切割
        plane = vtk.vtkPlane()
        plane.SetOrigin(0, 0, z_height)
        plane.SetNormal(0, 0, 1)  # Z轴方向
        
        # 使用平面切割模型
        cutter = vtk.vtkCutter()
        cutter.SetInputData(self.model)
        cutter.SetCutFunction(plane)
        cutter.Update()
        
        # 提取切割结果
        cut_poly = cutter.GetOutput()
        
        # 提取投影区域坐标
        current_regions = self.extract_projection_regions(cut_poly)
        
        # 比较与前一次投影的区域变化
        new_regions = self.compare_projection_regions(current_regions, self.previous_projection_regions)
        
        # 输出区域信息
        print(f"Z={z_height:.3f}处的投影包含 {len(current_regions)} 个连通域")
        
        if new_regions:
            print(f"发现 {len(new_regions)} 个新增区域（局部最低点）:")
            for i, region in enumerate(new_regions):
                print(f"  局部最低点区域 {i+1}: {len(region)} 个坐标点")
                # 输出区域的边界坐标
                if region:
                    x_coords = [p[0] for p in region]
                    y_coords = [p[1] for p in region]
                    x_min, x_max = min(x_coords), max(x_coords)
                    y_min, y_max = min(y_coords), max(y_coords)
                    print(f"    边界: X[{x_min:.3f}, {x_max:.3f}], Y[{y_min:.3f}, {y_max:.3f}]")
                    
                    # 输出详细坐标（前几个点作为示例）
                    sample_coords = region[:min(5, len(region))]
                    coords_str = ", ".join([f"({p[0]:.3f}, {p[1]:.3f})" for p in sample_coords])
                    if len(region) > 5:
                        coords_str += f" ... (共{len(region)}个点)"
                    print(f"    坐标: {coords_str}")
        else:
            if self.previous_projection_regions is not None:
                print("  当前层所有区域都与上一层连通，无新增区域")
        
        # 更新前一次投影区域
        self.previous_projection_regions = current_regions
        
        # 计算连通域数量 - 使用PolyDataConnectivityFilter处理面片
        # 首先将线段转换为面片
        surface_filter = vtk.vtkContourTriangulator()
        surface_filter.SetInputData(cut_poly)
        surface_filter.Update()
        
        # 使用PolyDataConnectivityFilter计算连通域
        connectivity_filter = vtk.vtkPolyDataConnectivityFilter()
        connectivity_filter.SetInputConnection(surface_filter.GetOutputPort())
        connectivity_filter.SetExtractionModeToAllRegions()
        connectivity_filter.Update()
        
        # 创建投影渲染器
        renderer = vtk.vtkRenderer()
        renderer.SetBackground(1, 1, 1)  # 白色背景
        
        # 创建渲染窗口
        render_window = vtk.vtkRenderWindow()
        render_window.AddRenderer(renderer)
        render_window.SetOffScreenRendering(1)  # 离屏渲染
        
        # 设置窗口大小
        window_size = 800
        render_window.SetSize(window_size, window_size)
        
        # 创建切割结果的映射器和actor
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputData(cut_poly)
        
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(0, 0, 0)  # 黑色线条
        actor.GetProperty().SetLineWidth(2)
        
        # 添加actor到渲染器
        renderer.AddActor(actor)
        
        # 设置相机位置为俯视图
        camera = renderer.GetActiveCamera()
        camera.ParallelProjectionOn()
        camera.SetPosition(0, 0, z_height + 1)  # 相机位置在切割平面上方
        camera.SetFocalPoint(0, 0, z_height)    # 焦点在切割平面上
        camera.SetViewUp(0, 1, 0)               # 设置视图方向
        
        # 重置相机以适应所有对象
        renderer.ResetCamera()
        
        # 调整相机缩放以适应模型
        x_range = self.bounds[1] - self.bounds[0]
        y_range = self.bounds[3] - self.bounds[2]
        max_range = max(x_range, y_range)
        camera.SetParallelScale(max_range * 0.6)  # 设置合适的缩放比例
        
        # 渲染场景
        render_window.Render()
        
        # 创建窗口到图像的过滤器
        window_to_image = vtk.vtkWindowToImageFilter()
        window_to_image.SetInput(render_window)
        window_to_image.SetInputBufferTypeToRGB()
        window_to_image.ReadFrontBufferOff()
        window_to_image.Update()
        
        # 保存图像
        output_file = os.path.join(self.output_dir, f"projection_{index:02d}_z{z_height:.2f}.png")
        writer = vtk.vtkPNGWriter()
        writer.SetFileName(output_file)
        writer.SetInputConnection(window_to_image.GetOutputPort())
        writer.Write()
        
        print(f"投影已保存: {output_file}")
        return output_file, current_regions
    
    def generate_all_projections(self):
        """
        生成所有投影图像并检测区域变化
        
        返回:
            保存的图像文件路径列表
        """
        heights = self.get_projection_heights()
        output_files = []
        
        print("\n开始生成投影并检测区域变化...")
        print("=" * 60)
        
        for i, height in enumerate(heights):
            print(f"\n处理投影 {i+1}/{len(heights)}:")
            output_file, regions = self.create_projection(height, i)
            output_files.append(output_file)
            
        print("=" * 60)
        print("所有投影生成完成！")
        return output_files


def main():
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='3D模型投影工具 - 将3D模型在不同Z高度投影到XOY平面')
    parser.add_argument('input_file', help='输入的3D模型文件路径 (STL, PLY, OBJ格式)')
    parser.add_argument('--output-dir', '-o', default='./projections', 
                        help='输出投影图像的目录 (默认: ./projections)')
    parser.add_argument('--interval', '-i', type=float, default=0.05,
                        help='投影间隔距离，单位mm (默认: 0.05mm)')
    
    args = parser.parse_args()
    
    try:
        # 创建模型投影器并生成投影
        projector = ModelProjector(args.input_file, args.output_dir, args.interval)
        output_files = projector.generate_all_projections()
        
        print(f"\n成功生成 {len(output_files)} 个投影图像:")
        for file in output_files:
            print(f"  - {file}")
            
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        return 1
        
    return 0


if __name__ == "__main__":
    sys.exit(main())