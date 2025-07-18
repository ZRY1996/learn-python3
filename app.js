class Model3DViewer {
    constructor() {
        this.viewports = [];
        this.models = [null, null, null];
        this.wireframeMode = false;
        this.isSync = false;
        this.loadingStates = [false, false, false];
        
        this.init();
    }

    init() {
        // 初始化三个视窗
        for (let i = 0; i < 3; i++) {
            this.initViewport(i);
        }
        
        // 绑定文件输入事件
        this.bindFileInputs();
        
        // 开始渲染循环
        this.animate();
    }

    initViewport(index) {
        const viewportElement = document.getElementById(`viewport${index + 1}`);
        const loadingElement = document.getElementById(`loading${index + 1}`);
        
        // 创建场景
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0xf0f0f0);
        
        // 创建相机
        const camera = new THREE.PerspectiveCamera(
            75,
            viewportElement.clientWidth / (viewportElement.clientHeight - 60),
            0.1,
            1000
        );
        camera.position.set(0, 0, 5);
        
        // 创建渲染器
        const renderer = new THREE.WebGLRenderer({ 
            antialias: true,
            alpha: true
        });
        renderer.setSize(
            viewportElement.clientWidth,
            viewportElement.clientHeight - 60
        );
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        
        // 添加到DOM
        viewportElement.appendChild(renderer.domElement);
        
        // 创建控制器
        const controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.05;
        controls.enableZoom = true;
        controls.enablePan = true;
        controls.enableRotate = true;
        
        // 添加灯光
        this.addLights(scene);
        
        // 绑定同步事件
        this.bindSyncEvents(controls, index);
        
        // 存储视窗信息
        this.viewports[index] = {
            scene,
            camera,
            renderer,
            controls,
            element: viewportElement,
            loadingElement
        };
        
        // 隐藏加载指示器
        loadingElement.style.display = 'none';
        
        // 处理窗口大小变化
        window.addEventListener('resize', () => this.handleResize(index));
    }

    addLights(scene) {
        // 环境光
        const ambientLight = new THREE.AmbientLight(0x404040, 0.6);
        scene.add(ambientLight);
        
        // 主方向光
        const directionalLight1 = new THREE.DirectionalLight(0xffffff, 0.8);
        directionalLight1.position.set(1, 1, 1);
        directionalLight1.castShadow = true;
        directionalLight1.shadow.mapSize.width = 2048;
        directionalLight1.shadow.mapSize.height = 2048;
        scene.add(directionalLight1);
        
        // 补充方向光
        const directionalLight2 = new THREE.DirectionalLight(0xffffff, 0.4);
        directionalLight2.position.set(-1, -1, -1);
        scene.add(directionalLight2);
        
        // 点光源
        const pointLight = new THREE.PointLight(0xffffff, 0.5, 100);
        pointLight.position.set(0, 10, 10);
        scene.add(pointLight);
    }

    bindSyncEvents(controls, index) {
        let isUpdating = false;
        
        const syncTransformation = () => {
            if (isUpdating || !this.isSync) return;
            
            isUpdating = true;
            this.showSyncIndicator();
            
            const sourceCamera = this.viewports[index].camera;
            const sourceControls = this.viewports[index].controls;
            
            // 同步到其他视窗
            this.viewports.forEach((viewport, i) => {
                if (i !== index && viewport) {
                    // 同步相机位置和目标
                    viewport.camera.position.copy(sourceCamera.position);
                    viewport.camera.quaternion.copy(sourceCamera.quaternion);
                    viewport.controls.target.copy(sourceControls.target);
                    viewport.controls.update();
                }
            });
            
            setTimeout(() => {
                this.hideSyncIndicator();
                isUpdating = false;
            }, 100);
        };
        
        controls.addEventListener('change', syncTransformation);
    }

    bindFileInputs() {
        for (let i = 0; i < 3; i++) {
            const input = document.getElementById(`fileInput${i + 1}`);
            input.addEventListener('change', (event) => {
                const file = event.target.files[0];
                if (file) {
                    this.loadModel(file, i);
                }
            });
        }
    }

    async loadModel(file, viewportIndex) {
        const viewport = this.viewports[viewportIndex];
        if (!viewport) return;
        
        // 显示加载状态
        this.showLoading(viewportIndex);
        
        try {
            const extension = file.name.split('.').pop().toLowerCase();
            let loader;
            
            // 根据文件类型选择加载器
            switch (extension) {
                case 'stl':
                    loader = new THREE.STLLoader();
                    break;
                case 'ply':
                    loader = new THREE.PLYLoader();
                    break;
                case 'obj':
                    loader = new THREE.OBJLoader();
                    break;
                default:
                    throw new Error('不支持的文件格式');
            }
            
            // 读取文件
            const fileData = await this.readFile(file);
            
            // 加载模型
            const geometry = await this.loadGeometry(loader, fileData, extension);
            
            // 创建材质
            const material = new THREE.MeshPhongMaterial({
                color: this.getModelColor(viewportIndex),
                shininess: 100,
                side: THREE.DoubleSide
            });
            
            // 创建网格
            let mesh;
            if (extension === 'obj') {
                // OBJ文件返回的是Group对象
                mesh = geometry;
                mesh.traverse((child) => {
                    if (child.isMesh) {
                        child.material = material;
                        child.castShadow = true;
                        child.receiveShadow = true;
                    }
                });
            } else {
                mesh = new THREE.Mesh(geometry, material);
                mesh.castShadow = true;
                mesh.receiveShadow = true;
            }
            
            // 清除之前的模型
            this.clearModel(viewportIndex);
            
            // 添加新模型到场景
            viewport.scene.add(mesh);
            this.models[viewportIndex] = mesh;
            
            // 调整模型大小和位置
            this.fitModelToView(mesh, viewport);
            
            // 更新模型信息
            this.updateModelInfo(viewportIndex, file.name, geometry);
            
            // 启用同步
            this.isSync = true;
            
        } catch (error) {
            console.error('加载模型失败:', error);
            alert(`加载模型失败: ${error.message}`);
        } finally {
            this.hideLoading(viewportIndex);
        }
    }

    readFile(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = (event) => resolve(event.target.result);
            reader.onerror = () => reject(new Error('文件读取失败'));
            reader.readAsArrayBuffer(file);
        });
    }

    loadGeometry(loader, fileData, extension) {
        return new Promise((resolve, reject) => {
            try {
                if (extension === 'obj') {
                    // OBJ文件需要字符串数据
                    const textData = new TextDecoder().decode(fileData);
                    const result = loader.parse(textData);
                    resolve(result);
                } else {
                    // STL和PLY文件使用ArrayBuffer
                    const result = loader.parse(fileData);
                    resolve(result);
                }
            } catch (error) {
                reject(error);
            }
        });
    }

    getModelColor(index) {
        const colors = [0x667eea, 0xe74c3c, 0x2ecc71];
        return colors[index % colors.length];
    }

    clearModel(viewportIndex) {
        const viewport = this.viewports[viewportIndex];
        if (this.models[viewportIndex]) {
            viewport.scene.remove(this.models[viewportIndex]);
            this.models[viewportIndex] = null;
        }
        
        // 清除模型信息
        const existingInfo = viewport.element.querySelector('.model-info');
        if (existingInfo) {
            existingInfo.remove();
        }
    }

    fitModelToView(mesh, viewport) {
        // 计算模型边界框
        const box = new THREE.Box3().setFromObject(mesh);
        const size = box.getSize(new THREE.Vector3());
        const center = box.getCenter(new THREE.Vector3());
        
        // 将模型移动到原点
        mesh.position.sub(center);
        
        // 计算适合的缩放比例
        const maxDimension = Math.max(size.x, size.y, size.z);
        const scale = 2 / maxDimension;
        mesh.scale.setScalar(scale);
        
        // 调整相机位置
        const distance = Math.max(2, maxDimension * 0.8);
        viewport.camera.position.set(distance, distance, distance);
        viewport.camera.lookAt(0, 0, 0);
        viewport.controls.target.set(0, 0, 0);
        viewport.controls.update();
    }

    updateModelInfo(viewportIndex, fileName, geometry) {
        const viewport = this.viewports[viewportIndex];
        
        // 计算顶点数
        let vertexCount = 0;
        if (geometry.isBufferGeometry) {
            vertexCount = geometry.attributes.position ? geometry.attributes.position.count : 0;
        } else if (geometry.isGroup) {
            // 对于OBJ文件的Group对象
            geometry.traverse((child) => {
                if (child.isMesh && child.geometry.attributes.position) {
                    vertexCount += child.geometry.attributes.position.count;
                }
            });
        }
        
        // 创建信息显示
        const infoDiv = document.createElement('div');
        infoDiv.className = 'model-info';
        infoDiv.innerHTML = `
            <div><strong>${fileName}</strong></div>
            <div>顶点数: ${vertexCount.toLocaleString()}</div>
        `;
        
        viewport.element.appendChild(infoDiv);
    }

    showLoading(index) {
        this.loadingStates[index] = true;
        const loadingElement = this.viewports[index].loadingElement;
        loadingElement.style.display = 'block';
        loadingElement.innerHTML = `
            <div class="spinner"></div>
            正在加载模型...
        `;
    }

    hideLoading(index) {
        this.loadingStates[index] = false;
        const loadingElement = this.viewports[index].loadingElement;
        loadingElement.style.display = 'none';
    }

    showSyncIndicator() {
        const indicator = document.getElementById('syncIndicator');
        indicator.classList.add('active');
    }

    hideSyncIndicator() {
        const indicator = document.getElementById('syncIndicator');
        indicator.classList.remove('active');
    }

    handleResize(index) {
        const viewport = this.viewports[index];
        if (!viewport) return;
        
        const width = viewport.element.clientWidth;
        const height = viewport.element.clientHeight - 60;
        
        viewport.camera.aspect = width / height;
        viewport.camera.updateProjectionMatrix();
        viewport.renderer.setSize(width, height);
    }

    animate() {
        requestAnimationFrame(() => this.animate());
        
        // 更新所有视窗
        this.viewports.forEach((viewport, index) => {
            if (viewport && !this.loadingStates[index]) {
                viewport.controls.update();
                viewport.renderer.render(viewport.scene, viewport.camera);
            }
        });
    }

    // 全局方法
    resetView() {
        this.viewports.forEach((viewport) => {
            if (viewport) {
                viewport.camera.position.set(5, 5, 5);
                viewport.camera.lookAt(0, 0, 0);
                viewport.controls.target.set(0, 0, 0);
                viewport.controls.update();
            }
        });
    }

    toggleWireframe() {
        this.wireframeMode = !this.wireframeMode;
        
        this.models.forEach((model) => {
            if (model) {
                if (model.isMesh) {
                    model.material.wireframe = this.wireframeMode;
                } else if (model.isGroup) {
                    model.traverse((child) => {
                        if (child.isMesh) {
                            child.material.wireframe = this.wireframeMode;
                        }
                    });
                }
            }
        });
    }
}

// 全局变量和函数
let viewer;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    viewer = new Model3DViewer();
});

// 全局函数供HTML调用
function resetView() {
    if (viewer) {
        viewer.resetView();
    }
}

function toggleWireframe() {
    if (viewer) {
        viewer.toggleWireframe();
    }
}

// 处理拖拽上传
document.addEventListener('DOMContentLoaded', () => {
    const viewports = document.querySelectorAll('.viewport');
    
    viewports.forEach((viewport, index) => {
        // 拖拽进入
        viewport.addEventListener('dragover', (e) => {
            e.preventDefault();
            viewport.style.borderColor = '#667eea';
            viewport.style.backgroundColor = 'rgba(102, 126, 234, 0.1)';
        });
        
        // 拖拽离开
        viewport.addEventListener('dragleave', (e) => {
            e.preventDefault();
            viewport.style.borderColor = '';
            viewport.style.backgroundColor = '';
        });
        
        // 文件放置
        viewport.addEventListener('drop', (e) => {
            e.preventDefault();
            viewport.style.borderColor = '';
            viewport.style.backgroundColor = '';
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                const file = files[0];
                const extension = file.name.split('.').pop().toLowerCase();
                
                if (['stl', 'ply', 'obj'].includes(extension)) {
                    viewer.loadModel(file, index);
                } else {
                    alert('请上传STL、PLY或OBJ格式的文件');
                }
            }
        });
    });
});

// 错误处理
window.addEventListener('error', (e) => {
    console.error('发生错误:', e.error);
});

// 处理未捕获的Promise拒绝
window.addEventListener('unhandledrejection', (e) => {
    console.error('Promise拒绝:', e.reason);
    e.preventDefault();
});