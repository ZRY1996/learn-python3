#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
3D模型投影工具 - 将3D模型在不同Z高度投影到XOY平面
支持STL、PLY和OBJ格式的3D模型
计算每次投影中的连通域数量
"""

import os
import sys
import vtk
import argparse
import numpy as np
from vtk.util.numpy_support import vtk_to_numpy


class ModelProjector:
    def __init__(self, input_file, output_dir="./projections"):
        """
        初始化模型投影器
        
        参数:
            input_file: 输入的3D模型文件路径 (STL, PLY, OBJ格式)
            output_dir: 输出投影图像的目录
        """
        self.input_file = input_file
        self.output_dir = output_dir
        self.model = None
        self.bounds = None
        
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
        从Z轴最低点开始，每隔模型高度的五分之一生成一个投影
        
        返回:
            包含投影高度的列表
        """
        z_min = self.bounds[4]
        z_max = self.bounds[5]
        z_height = z_max - z_min
        
        # 计算6个投影位置（包括最低点和最高点）
        heights = [z_min + (i * z_height / 5) for i in range(6)]
        
        print(f"将在以下Z高度生成投影: {[f'{h:.2f}' for h in heights]}")
        return heights
    
    def create_projection(self, z_height, index):
        """
        在指定Z高度创建模型的XOY平面投影
        
        参数:
            z_height: 投影平面的Z高度
            index: 投影索引（用于文件命名）
            
        返回:
            保存的图像文件路径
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
        
        # 获取连通域数量
        num_regions = connectivity_filter.GetNumberOfExtractedRegions()
        print(f"Z={z_height:.2f}处的投影包含 {num_regions} 个连通域")
        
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
        return output_file
    
    def generate_all_projections(self):
        """
        生成所有投影图像
        
        返回:
            保存的图像文件路径列表
        """
        heights = self.get_projection_heights()
        output_files = []
        
        for i, height in enumerate(heights):
            output_file = self.create_projection(height, i)
            output_files.append(output_file)
            
        return output_files


def main():
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='3D模型投影工具 - 将3D模型在不同Z高度投影到XOY平面')
    parser.add_argument('input_file', help='输入的3D模型文件路径 (STL, PLY, OBJ格式)')
    parser.add_argument('--output-dir', '-o', default='./projections', 
                        help='输出投影图像的目录 (默认: ./projections)')
    
    args = parser.parse_args()
    
    try:
        # 创建模型投影器并生成投影
        projector = ModelProjector(args.input_file, args.output_dir)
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