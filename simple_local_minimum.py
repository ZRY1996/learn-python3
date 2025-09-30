"""
简化版局部最低点检测算法
不依赖NumPy，使用纯Python实现
演示按层遍历检查区域连通性的核心逻辑
"""

from typing import List, Set, Tuple, Dict
from collections import deque


class SimpleLocalMinimumDetector:
    """简化版局部最低点检测器"""
    
    def __init__(self, data: List[List[List[float]]]):
        """
        初始化检测器
        
        Args:
            data: 3D数据列表，格式为 [depth][height][width]
        """
        self.data = data
        self.depth = len(data)
        self.height = len(data[0]) if data else 0
        self.width = len(data[0][0]) if data and data[0] else 0
        
    def find_local_minima(self) -> List[Tuple[int, int, int]]:
        """
        找到所有局部最低点
        
        Returns:
            局部最低点坐标列表 [(z, y, x), ...]
        """
        local_minima = []
        
        # 存储上一层的所有区域坐标
        previous_layer_regions = set()
        
        print(f"开始按层遍历，数据形状: {self.depth}×{self.height}×{self.width}")
        
        # 按层遍历（从上到下）
        for z in range(self.depth):
            print(f"\n--- 处理第 {z} 层 ---")
            current_layer = self.data[z]
            
            # 找到当前层的所有区域
            current_regions = self._find_regions_in_layer(current_layer, z)
            print(f"当前层找到 {len(current_regions)} 个区域")
            
            # 收集当前层所有区域的坐标
            current_layer_coords = set()
            
            # 检查每个当前层区域是否与上一层连通
            for region_id, region_coords in current_regions.items():
                current_layer_coords.update(region_coords)
                
                if not self._is_connected_to_previous_layer(region_coords, previous_layer_regions):
                    # 如果不连通，则这是新增区域，找到其最低点
                    min_point = self._find_region_minimum(region_coords)
                    local_minima.append(min_point)
                    print(f"  区域 {region_id} 不连通，最低点: {min_point}")
                else:
                    print(f"  区域 {region_id} 与上层连通，不是最低点")
            
            # 更新上一层区域信息
            previous_layer_regions = current_layer_coords
        
        return local_minima
    
    def _find_regions_in_layer(self, layer: List[List[float]], z: int) -> Dict[int, Set[Tuple[int, int, int]]]:
        """
        在单层中找到所有连通区域
        
        Args:
            layer: 2D层数据
            z: 层的z坐标
            
        Returns:
            区域字典 {region_id: set of coordinates}
        """
        visited = [[False for _ in range(self.width)] for _ in range(self.height)]
        regions = {}
        region_id = 0
        
        for y in range(self.height):
            for x in range(self.width):
                if not visited[y][x] and self._is_significant_point(layer[y][x]):
                    # 使用BFS找到连通区域
                    region_coords = self._bfs_region(layer, (y, x), visited, z)
                    if region_coords:
                        regions[region_id] = region_coords
                        region_id += 1
        
        return regions
    
    def _is_significant_point(self, value: float) -> bool:
        """判断点是否显著（用于区域检测）"""
        return value < 7.0  # 阈值，可以根据需要调整
    
    def _bfs_region(self, layer: List[List[float]], start: Tuple[int, int], 
                   visited: List[List[bool]], z: int) -> Set[Tuple[int, int, int]]:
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
        if visited[y][x]:
            return set()
        
        queue = deque([(y, x)])
        region = set()
        threshold = layer[y][x]  # 使用起始点的值作为阈值
        
        while queue:
            cy, cx = queue.popleft()
            
            if (cy < 0 or cy >= self.height or cx < 0 or cx >= self.width or 
                visited[cy][cx] or abs(layer[cy][cx] - threshold) > 1.0):  # 容差阈值
                continue
            
            visited[cy][cx] = True
            region.add((z, cy, cx))
            
            # 检查4连通邻域
            for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ny, nx = cy + dy, cx + dx
                if (0 <= ny < self.height and 0 <= nx < self.width and 
                    not visited[ny][nx]):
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
            # 检查上一层对应位置及其邻域（26连通）
            for dz in [-1]:  # 只检查上一层
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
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
            value = self.data[z][y][x]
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
        print(f"\n=== 找到 {len(minima)} 个局部最低点 ===")
        for i, (z, y, x) in enumerate(minima):
            value = self.data[z][y][x]
            print(f"  {i+1}. 位置: ({z}, {y}, {x}), 值: {value:.4f}")


def create_simple_test_data() -> List[List[List[float]]]:
    """
    创建简单的测试数据
    
    Returns:
        测试用的3D数组
    """
    # 创建一个简单的测试数据：10×15×15
    depth, height, width = 10, 15, 15
    data = [[[8.0 for _ in range(width)] for _ in range(height)] for _ in range(depth)]
    
    # 情况1：第一层出现的区域（应该是最低点）
    for y in range(5, 9):
        for x in range(5, 9):
            data[0][y][x] = 4.0
    data[0][6][6] = 2.0  # 最低点
    
    # 情况2：连通区域（不应该是最低点）
    # 第1层延续第0层的区域
    for y in range(5, 9):
        for x in range(5, 9):
            data[1][y][x] = 3.5
    data[1][6][6] = 1.8
    
    # 情况3：新出现的独立区域（应该是最低点）
    # 第3层出现新区域
    for y in range(10, 13):
        for x in range(10, 13):
            data[3][y][x] = 5.0
    data[3][11][11] = 2.5
    
    # 情况4：分离后重新出现（应该是最低点）
    # 第0层有区域
    for y in range(2, 5):
        for x in range(2, 5):
            data[0][y][x] = 4.5
    data[0][3][3] = 2.2
    
    # 第1-2层没有对应区域
    # 第4层重新出现
    for y in range(2, 5):
        for x in range(2, 5):
            data[4][y][x] = 4.0
    data[4][3][3] = 1.5
    
    return data


def demonstrate_algorithm():
    """演示算法工作原理"""
    print("=== 改进的局部最低点检测算法演示 ===\n")
    print("算法核心思想：")
    print("1. 按层从上到下遍历3D数据")
    print("2. 在每层中找到所有连通区域")
    print("3. 检查当前层的区域是否与上一层的区域连通")
    print("4. 如果不连通，则该区域是新增的，其最低点为局部最低点")
    print("5. 连通性检查使用26邻域连通（包括面、边、角相邻）")
    print()
    
    # 创建测试数据
    test_data = create_simple_test_data()
    print(f"测试数据形状: {len(test_data)}×{len(test_data[0])}×{len(test_data[0][0])}")
    
    # 创建检测器
    detector = SimpleLocalMinimumDetector(test_data)
    
    # 找到局部最低点
    minima = detector.find_local_minima()
    
    # 显示结果
    detector.visualize_minima(minima)
    
    print("\n=== 算法优势 ===")
    print("✓ 正确处理连通区域：连通的区域不会被重复标记为最低点")
    print("✓ 识别新增区域：只有与上层不连通的区域才被认为是新的最低点")
    print("✓ 处理复杂情况：能够处理区域分离、合并等复杂情况")
    print("✓ 空间连通性：考虑3D空间中的真实连通关系")


def test_edge_cases():
    """测试边界情况"""
    print("\n=== 边界情况测试 ===")
    
    # 测试1：空数据
    empty_data = []
    try:
        detector = SimpleLocalMinimumDetector(empty_data)
        minima = detector.find_local_minima()
        print(f"✓ 空数据测试：找到 {len(minima)} 个最低点")
    except Exception as e:
        print(f"✗ 空数据测试失败：{e}")
    
    # 测试2：单层数据
    single_layer = [[[1.0, 2.0], [3.0, 0.5]]]
    detector2 = SimpleLocalMinimumDetector(single_layer)
    minima2 = detector2.find_local_minima()
    print(f"✓ 单层数据测试：找到 {len(minima2)} 个最低点")
    
    # 测试3：所有值相同的数据
    uniform_data = [[[5.0 for _ in range(3)] for _ in range(3)] for _ in range(3)]
    detector3 = SimpleLocalMinimumDetector(uniform_data)
    minima3 = detector3.find_local_minima()
    print(f"✓ 均匀数据测试：找到 {len(minima3)} 个最低点")


if __name__ == "__main__":
    demonstrate_algorithm()
    test_edge_cases()