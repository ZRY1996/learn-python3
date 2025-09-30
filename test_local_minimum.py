"""
局部最低点算法的综合测试
验证改进后的算法正确性
"""

import numpy as np
import matplotlib.pyplot as plt
from local_minimum_detector import LocalMinimumDetector
from connectivity_utils import ConnectivityChecker, create_layered_test_data
import sys


def create_complex_test_case() -> np.ndarray:
    """
    创建复杂的测试用例
    包含多种情况：连通区域、独立区域、合并区域等
    
    Returns:
        复杂测试数据
    """
    data = np.ones((12, 20, 20)) * 8.0
    
    # 情况1：连通的区域（不是最低点）
    # 从层1到层4的连续区域
    for z in range(1, 5):
        data[z, 2:6, 2:6] = 6.0 - z * 0.5  # 逐层递减
    data[3, 3:5, 3:5] = 3.0  # 最低点在层3
    
    # 情况2：独立出现的区域（是最低点）
    # 在层6突然出现的新区域
    data[6, 10:14, 10:14] = 4.0
    data[6, 11:13, 11:13] = 2.0  # 最低点
    
    # 情况3：分离后重新出现的区域（是最低点）
    # 层2-3有区域，层4-5消失，层6重新出现
    data[2, 15:18, 5:8] = 5.0
    data[3, 15:18, 5:8] = 4.5
    # 层4-5没有对应区域
    data[6, 15:18, 5:8] = 3.5  # 重新出现，应该被识别为新的最低点
    data[6, 16, 6] = 2.5
    
    # 情况4：两个区域合并的情况
    # 层7：两个独立区域
    data[7, 1:4, 1:4] = 5.0
    data[7, 1:4, 6:9] = 5.0
    # 层8：区域合并
    data[8, 1:4, 1:9] = 4.0
    data[8, 2, 4:6] = 3.0  # 合并区域的最低点
    
    # 情况5：边界情况 - 靠近数据边缘的区域
    data[9, 0:3, 0:3] = 3.0
    data[9, 1, 1] = 1.5
    
    data[10, 17:20, 17:20] = 3.5
    data[10, 18, 18] = 1.8
    
    return data


def visualize_layer(data: np.ndarray, layer_idx: int, minima: list = None):
    """
    可视化指定层的数据
    
    Args:
        data: 3D数据数组
        layer_idx: 层索引
        minima: 最低点列表（可选）
    """
    plt.figure(figsize=(8, 6))
    plt.imshow(data[layer_idx], cmap='viridis', origin='lower')
    plt.colorbar(label='Value')
    plt.title(f'Layer {layer_idx}')
    
    # 标记最低点
    if minima:
        for z, y, x in minima:
            if z == layer_idx:
                plt.plot(x, y, 'r*', markersize=15, label='Local Minimum')
        plt.legend()
    
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.show()


def run_comprehensive_test():
    """运行综合测试"""
    print("=== 局部最低点算法综合测试 ===\n")
    
    # 测试1：简单测试用例
    print("--- 测试1：基本功能测试 ---")
    from local_minimum_detector import create_test_data
    
    simple_data = create_test_data()
    detector1 = LocalMinimumDetector(simple_data)
    minima1 = detector1.find_local_minima()
    
    print(f"简单测试数据形状: {simple_data.shape}")
    detector1.visualize_minima(minima1)
    print()
    
    # 测试2：复杂测试用例
    print("--- 测试2：复杂情况测试 ---")
    complex_data = create_complex_test_case()
    detector2 = LocalMinimumDetector(complex_data)
    minima2 = detector2.find_local_minima()
    
    print(f"复杂测试数据形状: {complex_data.shape}")
    detector2.visualize_minima(minima2)
    print()
    
    # 测试3：连通性验证
    print("--- 测试3：连通性检查验证 ---")
    layered_data = create_layered_test_data()
    detector3 = LocalMinimumDetector(layered_data)
    minima3 = detector3.find_local_minima()
    
    print(f"分层测试数据形状: {layered_data.shape}")
    detector3.visualize_minima(minima3)
    print()
    
    # 分析结果
    print("--- 结果分析 ---")
    print(f"简单测试找到 {len(minima1)} 个最低点")
    print(f"复杂测试找到 {len(minima2)} 个最低点")
    print(f"分层测试找到 {len(minima3)} 个最低点")
    
    return minima1, minima2, minima3


def validate_algorithm_logic():
    """验证算法逻辑的正确性"""
    print("\n=== 算法逻辑验证 ===")
    
    # 创建一个简单的验证用例
    validation_data = np.ones((5, 10, 10)) * 5.0
    
    # 层0：一个区域
    validation_data[0, 3:7, 3:7] = 3.0
    validation_data[0, 4:6, 4:6] = 2.0
    
    # 层1：同一个区域延续（连通，不应该是最低点）
    validation_data[1, 3:7, 3:7] = 2.8
    validation_data[1, 4:6, 4:6] = 1.8
    
    # 层2：区域消失
    # 没有对应区域
    
    # 层3：新区域出现（不连通，应该是最低点）
    validation_data[3, 3:7, 3:7] = 2.5
    validation_data[3, 4:6, 4:6] = 1.5
    
    # 层4：另一个完全独立的区域（应该是最低点）
    validation_data[4, 1:3, 1:3] = 2.0
    validation_data[4, 1, 1] = 1.0
    
    detector = LocalMinimumDetector(validation_data)
    minima = detector.find_local_minima()
    
    print("验证用例结果:")
    detector.visualize_minima(minima)
    
    # 预期结果分析
    print("\n预期结果分析:")
    print("- 层0的区域：应该被识别为最低点（第一层出现）")
    print("- 层1的区域：不应该是最低点（与层0连通）")
    print("- 层3的区域：应该被识别为最低点（与之前层不连通）")
    print("- 层4的区域：应该被识别为最低点（独立新区域）")
    
    expected_count = 3
    if len(minima) == expected_count:
        print(f"✓ 算法正确：找到了预期的 {expected_count} 个最低点")
    else:
        print(f"✗ 算法可能有问题：找到 {len(minima)} 个最低点，预期 {expected_count} 个")
    
    return minima


def performance_test():
    """性能测试"""
    print("\n=== 性能测试 ===")
    
    import time
    
    # 测试不同大小的数据
    sizes = [(50, 50, 50), (100, 100, 100)]
    
    for depth, height, width in sizes:
        print(f"\n测试数据大小: {depth}×{height}×{width}")
        
        # 创建随机测试数据
        test_data = np.random.rand(depth, height, width) * 10
        
        # 添加一些明确的局部最低点
        for i in range(5):
            z = np.random.randint(1, depth-1)
            y = np.random.randint(5, height-5)
            x = np.random.randint(5, width-5)
            test_data[z, y-2:y+3, x-2:x+3] = 3.0
            test_data[z, y, x] = 1.0
        
        detector = LocalMinimumDetector(test_data)
        
        start_time = time.time()
        minima = detector.find_local_minima()
        end_time = time.time()
        
        print(f"  处理时间: {end_time - start_time:.4f} 秒")
        print(f"  找到最低点: {len(minima)} 个")
        print(f"  平均每个体素处理时间: {(end_time - start_time) / (depth * height * width) * 1000:.6f} 毫秒")


def main():
    """主函数"""
    try:
        # 运行所有测试
        minima1, minima2, minima3 = run_comprehensive_test()
        validation_minima = validate_algorithm_logic()
        performance_test()
        
        print("\n=== 测试总结 ===")
        print("✓ 基本功能测试完成")
        print("✓ 复杂情况测试完成")
        print("✓ 连通性验证完成")
        print("✓ 算法逻辑验证完成")
        print("✓ 性能测试完成")
        
        print("\n算法特点:")
        print("1. 按层遍历，检查区域连通性")
        print("2. 只有与上一层不连通的区域才被认为是新增区域")
        print("3. 新增区域的最低点被标记为局部最低点")
        print("4. 支持多种连通性定义（6、18、26连通）")
        print("5. 处理复杂的区域分离、合并情况")
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()