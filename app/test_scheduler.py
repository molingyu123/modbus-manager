import requests
import time


def test_scheduler():
    """测试调度器是否能正常工作"""
    base_url = "http://localhost:8000"

    print("=== 测试认证系统 ===")
    # 登录获取令牌
    login_data = {
        "username": "testuser",
        "password": "password123"
    }
    response = requests.post(f"{base_url}/api/auth/login", data=login_data)
    print(f"登录: {response.status_code}")
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data['access_token']
        print("登录成功，获取到令牌")

    # 设置请求头
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    print("\n=== 测试创建设备 ===")
    # 创建设备（使用模拟器的地址和端口）
    device_data = {
        "name": "Test Device",
        "ip": "127.0.0.1",
        "port": 5020,
        "slave_id": 1
    }
    response = requests.post(f"{base_url}/api/devices", json=device_data, headers=headers)
    print(f"创建设备: {response.status_code}")
    if response.status_code == 200:
        device = response.json()
        device_id = device['id']
        print(f"创建成功: {device['name']} (ID: {device_id})")

    print("\n=== 测试创建数据点 ===")
    # 创建数据点
    data_point_data = {
        "device_id": device_id,
        "name": "Temperature",
        "register_type": "holding",
        "address": 0,
        "count": 1,
        "data_type": "int16",
        "scale": 1.0,
        "unit": "°C",
        "enabled": True
    }
    response = requests.post(f"{base_url}/api/data-points", json=data_point_data, headers=headers)
    print(f"创建数据点: {response.status_code}")
    if response.status_code == 200:
        data_point = response.json()
        data_point_id = data_point['id']
        print(f"创建成功: {data_point['name']} (ID: {data_point_id})")

    print("\n=== 测试创建采集任务 ===")
    # 创建采集任务（启用状态）
    task_data = {
        "device_id": device_id,
        "interval_seconds": 5,
        "enabled": True
    }
    response = requests.post(f"{base_url}/api/tasks", json=task_data, headers=headers)
    print(f"创建采集任务: {response.status_code}")
    if response.status_code == 200:
        task = response.json()
        task_id = task['id']
        print(f"创建成功: 采集任务 (ID: {task_id}, 间隔: {task['interval_seconds']}秒)")

    print("\n=== 测试调度器工作 ===")
    # 等待调度器执行任务
    print("等待15秒，让调度器执行几次采集任务...")
    time.sleep(15)

    # 查询采集的数据
    response = requests.get(f"{base_url}/api/data?device_id={device_id}", headers=headers)
    print(f"查询数据: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"查询到 {len(data)} 条数据")
        if data:
            print("最新的5条数据:")
            for i, item in enumerate(data[:5]):
                print(f"  {i + 1}. 时间: {item['timestamp']}, 值: {item['parsed_value']} °C")

    print("\n=== 测试完成 ===")
    if len(data) > 0:
        print("✅ 调度器工作正常，成功采集到数据")
    else:
        print("❌ 调度器可能未正常工作，未采集到数据")


if __name__ == "__main__":
    test_scheduler()
