"""
局部最低点检测算法
按层遍历，检查区域连通性来判断是否为最低点
"""

from typing import List, Set, Tuple, Dict
import numpy as np
from collections import deque


class LocalMinimumDetector:
    """局部最低点检测器"""
    
    def __init__(self, data: np.ndarray):
        """
        初始化检测器
        
        Args:
            data: 3D数据数组，形状为 (depth, height, width)
        """
        self.data = data
        self.depth, self.height, self.width = data.shape
        
    def find_local_minima(self) -> List[Tuple[int, int, int]]:
        """
        找到所有局部最低点
        
        Returns:
            局部最低点坐标列表 [(z, y, x), ...]
        """
        local_minima = []
        
        # 存储每层的区域信息
        previous_regions = set()
        
        # 按层遍历（从上到下）
        for z in range(self.depth):
            current_layer = self.data[z]
            
            # 找到当前层的所有区域
            current_regions = self._find_regions_in_layer(current_layer, z)
            
            # 检查每个当前层区域是否与上一层连通
            for region_id, region_coords in current_regions.items():
                if not self._is_connected_to_previous_layer(region_coords, previous_regions):
                    # 如果不连通，则这是新增区域，找到其最低点
                    min_point = self._find_region_minimum(region_coords)
                    local_minima.append(min_point)
            
            # 更新上一层区域信息
            previous_regions = set()
            for region_coords in current_regions.values():
                previous_regions.update(region_coords)
        
        return local_minima
    
    def _find_regions_in_layer(self, layer: np.ndarray, z: int) -> Dict[int, Set[Tuple[int, int, int]]]:
        """
        在单层中找到所有连通区域
        
        Args:
            layer: 2D层数据
            z: 层的z坐标
            
        Returns:
            区域字典 {region_id: set of coordinates}
        """
        visited = np.zeros_like(layer, dtype=bool)
        regions = {}
        region_id = 0
        
        for y in range(self.height):
            for x in range(self.width):
                if not visited[y, x]:
                    # 使用BFS找到连通区域
                    region_coords = self._bfs_region(layer, (y, x), visited, z)
                    if region_coords:
                        regions[region_id] = region_coords
                        region_id += 1
        
        return regions
    
    def _bfs_region(self, layer: np.ndarray, start: Tuple[int, int], 
                   visited: np.ndarray, z: int) -> Set[Tuple[int, int, int]]:
        """
        使用BFS找到从起点开始的连通区域
        
        Args:
            layer: 2D层数据
            start: 起始坐标 (y, x)
            visited: 访问标记数组
            z: 层的z坐标
            
        Returns:
            区域坐标集合
        """
        y, x = start
        if visited[y, x]:
            return set()
        
        queue = deque([(y, x)])
        region = set()
        threshold = layer[y, x]  # 使用起始点的值作为阈值
        
        while queue:
            cy, cx = queue.popleft()
            
            if (cy < 0 or cy >= self.height or cx < 0 or cx >= self.width or 
                visited[cy, cx] or abs(layer[cy, cx] - threshold) > 0.1):  # 容差阈值
                continue
            
            visited[cy, cx] = True
            region.add((z, cy, cx))
            
            # 检查4连通邻域
            for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ny, nx = cy + dy, cx + dx
                if (0 <= ny < self.height and 0 <= nx < self.width and 
                    not visited[ny, nx]):
                    queue.append((ny, nx))
        
        return region
    
    def _is_connected_to_previous_layer(self, region_coords: Set[Tuple[int, int, int]], 
                                       previous_regions: Set[Tuple[int, int, int]]) -> bool:
        """
        检查当前区域是否与上一层的区域连通
        
        Args:
            region_coords: 当前区域坐标集合
            previous_regions: 上一层所有区域坐标集合
            
        Returns:
            是否连通
        """
        if not previous_regions:
            return False
        
        # 检查当前区域的每个点是否与上一层的点在空间上相邻
        for z, y, x in region_coords:
            # 检查上一层对应位置及其邻域
            for dz, dy, dx in [(-1, 0, 0), (-1, -1, 0), (-1, 1, 0), 
                              (-1, 0, -1), (-1, 0, 1), (-1, -1, -1), 
                              (-1, -1, 1), (-1, 1, -1), (-1, 1, 1)]:
                neighbor = (z + dz, y + dy, x + dx)
                if neighbor in previous_regions:
                    return True
        
        return False
    
    def _find_region_minimum(self, region_coords: Set[Tuple[int, int, int]]) -> Tuple[int, int, int]:
        """
        找到区域中的最低点
        
        Args:
            region_coords: 区域坐标集合
            
        Returns:
            最低点坐标
        """
        min_value = float('inf')
        min_point = None
        
        for z, y, x in region_coords:
            value = self.data[z, y, x]
            if value < min_value:
                min_value = value
                min_point = (z, y, x)
        
        return min_point
    
    def visualize_minima(self, minima: List[Tuple[int, int, int]]) -> None:
        """
        可视化最低点（简单打印）
        
        Args:
            minima: 最低点坐标列表
        """
        print(f"找到 {len(minima)} 个局部最低点:")
        for i, (z, y, x) in enumerate(minima):
            value = self.data[z, y, x]
            print(f"  {i+1}. 位置: ({z}, {y}, {x}), 值: {value:.4f}")


def create_test_data() -> np.ndarray:
    """
    创建测试数据
    
    Returns:
        测试用的3D数组
    """
    # 创建一个简单的测试数据：有几个局部最低点
    data = np.ones((10, 20, 20)) * 5.0
    
    # 添加一些局部最低点
    # 最低点1：在层2的中心区域
    data[2:4, 8:12, 8:12] = 2.0
    data[3, 9:11, 9:11] = 1.0  # 最低点
    
    # 最低点2：在层5的角落
    data[5:7, 2:5, 2:5] = 3.0
    data[6, 3, 3] = 1.5  # 最低点
    
    # 最低点3：在层8的边缘
    data[8:10, 15:18, 10:13] = 2.5
    data[9, 16, 11] = 1.2  # 最低点
    
    # 添加一些连通的区域（不是最低点）
    data[1:6, 5:8, 15:18] = 3.5  # 跨层连通区域
    
    return data


def main():
    """主函数，演示算法使用"""
    print("=== 局部最低点检测算法演示 ===\n")
    
    # 创建测试数据
    test_data = create_test_data()
    print(f"测试数据形状: {test_data.shape}")
    print(f"数据值范围: {test_data.min():.4f} - {test_data.max():.4f}\n")
    
    # 创建检测器
    detector = LocalMinimumDetector(test_data)
    
    # 找到局部最低点
    minima = detector.find_local_minima()
    
    # 显示结果
    detector.visualize_minima(minima)
    
    print("\n=== 算法说明 ===")
    print("1. 按层从上到下遍历3D数据")
    print("2. 在每层中找到所有连通区域")
    print("3. 检查当前层的区域是否与上一层的区域连通")
    print("4. 如果不连通，则该区域是新增的，其最低点为局部最低点")
    print("5. 连通性检查包括空间上的26邻域连通")


if __name__ == "__main__":
    main()