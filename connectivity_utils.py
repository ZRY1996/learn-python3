"""
连通性检查工具函数
提供更精确的区域连通性判断方法
"""

import numpy as np
from typing import Set, Tuple, List
from collections import defaultdict


class ConnectivityChecker:
    """连通性检查器"""
    
    def __init__(self, connectivity_type: str = "26"):
        """
        初始化连通性检查器
        
        Args:
            connectivity_type: 连通性类型，"6"(面连通), "18"(面边连通), "26"(面边角连通)
        """
        self.connectivity_type = connectivity_type
        self.neighbors = self._get_neighbor_offsets()
    
    def _get_neighbor_offsets(self) -> List[Tuple[int, int, int]]:
        """获取邻域偏移量"""
        if self.connectivity_type == "6":
            # 6连通：只考虑面相邻
            return [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
        elif self.connectivity_type == "18":
            # 18连通：面和边相邻
            neighbors = []
            for dz in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
                        if abs(dz) + abs(dy) + abs(dx) <= 2 and (dz, dy, dx) != (0, 0, 0):
                            neighbors.append((dz, dy, dx))
            return neighbors
        else:  # 26连通：面、边、角相邻
            neighbors = []
            for dz in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
                        if (dz, dy, dx) != (0, 0, 0):
                            neighbors.append((dz, dy, dx))
            return neighbors
    
    def are_regions_connected(self, region1: Set[Tuple[int, int, int]], 
                             region2: Set[Tuple[int, int, int]]) -> bool:
        """
        检查两个区域是否连通
        
        Args:
            region1: 第一个区域的坐标集合
            region2: 第二个区域的坐标集合
            
        Returns:
            是否连通
        """
        # 为了提高效率，将region2转换为集合（如果不是的话）
        region2_set = set(region2) if not isinstance(region2, set) else region2
        
        # 检查region1中的每个点是否与region2中的点相邻
        for z, y, x in region1:
            for dz, dy, dx in self.neighbors:
                neighbor = (z + dz, y + dy, x + dx)
                if neighbor in region2_set:
                    return True
        
        return False
    
    def find_connected_components(self, regions: List[Set[Tuple[int, int, int]]]) -> List[List[int]]:
        """
        找到区域之间的连通分量
        
        Args:
            regions: 区域列表
            
        Returns:
            连通分量列表，每个分量包含连通区域的索引
        """
        n = len(regions)
        if n == 0:
            return []
        
        # 构建邻接表
        adjacency = defaultdict(list)
        for i in range(n):
            for j in range(i + 1, n):
                if self.are_regions_connected(regions[i], regions[j]):
                    adjacency[i].append(j)
                    adjacency[j].append(i)
        
        # 使用DFS找连通分量
        visited = [False] * n
        components = []
        
        def dfs(node, component):
            visited[node] = True
            component.append(node)
            for neighbor in adjacency[node]:
                if not visited[neighbor]:
                    dfs(neighbor, component)
        
        for i in range(n):
            if not visited[i]:
                component = []
                dfs(i, component)
                components.append(component)
        
        return components
    
    def get_connectivity_info(self, regions: List[Set[Tuple[int, int, int]]]) -> dict:
        """
        获取区域连通性的详细信息
        
        Args:
            regions: 区域列表
            
        Returns:
            连通性信息字典
        """
        components = self.find_connected_components(regions)
        
        info = {
            'total_regions': len(regions),
            'connected_components': len(components),
            'components': components,
            'isolated_regions': [comp[0] for comp in components if len(comp) == 1],
            'connected_groups': [comp for comp in components if len(comp) > 1]
        }
        
        return info


def create_layered_test_data() -> np.ndarray:
    """
    创建分层测试数据，用于验证连通性检查
    
    Returns:
        测试数据数组
    """
    data = np.ones((8, 15, 15)) * 10.0
    
    # 第0层：两个独立区域
    data[0, 2:5, 2:5] = 5.0  # 区域A
    data[0, 8:11, 8:11] = 5.0  # 区域B
    
    # 第1层：区域A延续，区域B消失，出现新区域C
    data[1, 2:5, 2:5] = 4.0  # 区域A延续（连通）
    data[1, 10:13, 10:13] = 4.0  # 区域C新出现（不连通）
    
    # 第2层：区域A和C都延续
    data[2, 2:5, 2:5] = 3.0  # 区域A延续
    data[2, 10:13, 10:13] = 3.0  # 区域C延续
    
    # 第3层：区域A和C合并
    data[3, 2:13, 2:5] = 2.0  # 连接A和C的区域
    data[3, 10:13, 5:13] = 2.0
    
    # 第4层：合并区域延续
    data[4, 2:13, 2:13] = 1.0
    
    # 第5层：出现新的独立区域D
    data[5, 0:2, 0:2] = 6.0  # 区域D（新出现）
    data[5, 2:13, 2:13] = 1.0  # 原合并区域延续
    
    return data


def test_connectivity_checker():
    """测试连通性检查器"""
    print("=== 连通性检查器测试 ===\n")
    
    # 创建测试数据
    test_data = create_layered_test_data()
    print(f"测试数据形状: {test_data.shape}\n")
    
    # 测试不同连通性类型
    for conn_type in ["6", "18", "26"]:
        print(f"--- {conn_type}连通性测试 ---")
        checker = ConnectivityChecker(conn_type)
        
        # 创建一些测试区域
        region1 = {(0, 2, 2), (0, 2, 3), (0, 3, 2)}  # 第0层的一个小区域
        region2 = {(1, 2, 2), (1, 2, 3), (1, 3, 2)}  # 第1层的对应区域
        region3 = {(1, 8, 8), (1, 8, 9), (1, 9, 8)}  # 第1层的另一个区域
        
        print(f"  区域1和区域2连通: {checker.are_regions_connected(region1, region2)}")
        print(f"  区域1和区域3连通: {checker.are_regions_connected(region1, region3)}")
        print(f"  区域2和区域3连通: {checker.are_regions_connected(region2, region3)}")
        
        # 测试连通分量
        regions = [region1, region2, region3]
        info = checker.get_connectivity_info(regions)
        print(f"  连通分量数: {info['connected_components']}")
        print(f"  连通分量: {info['components']}")
        print()


if __name__ == "__main__":
    test_connectivity_checker()