#!/usr/bin/env python
# -*- coding: utf-8 -*-

import asyncio
import asyncpg
import psycopg2
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

# ========== 配置区域 - 请修改为您的实际信息 ==========
# 方式1：直接在这里修改
PG_HOST = "localhost"  # 或 "127.0.0.1"
PG_PORT = 5432
PG_USER = "postgres"
PG_PASSWORD = "123456"  # 修改为您的实际密码
PG_DATABASE = "modus_db"  # 修改为您的实际数据库名

# 方式2：从环境变量读取（如果设置了）
import os

PG_PASSWORD = os.getenv("PG_PASSWORD", PG_PASSWORD)
PG_DATABASE = os.getenv("PG_DATABASE", PG_DATABASE)


# =================================================


def test_psycopg2():
    """测试 psycopg2 同步连接"""
    print("\n" + "=" * 50)
    print("1. 测试 psycopg2 (同步连接)")
    print("=" * 50)
    try:
        conn = psycopg2.connect(
            host=PG_HOST,
            port=PG_PORT,
            user=PG_USER,
            password=PG_PASSWORD,
            database=PG_DATABASE,
            connect_timeout=5
        )
        cursor = conn.cursor()
        cursor.execute("SELECT version(), current_database(), current_user")
        row = cursor.fetchone()
        print(f"✅ psycopg2 连接成功!")
        print(f"   PostgreSQL 版本: {row[0][:50]}...")
        print(f"   当前数据库: {row[1]}")
        print(f"   当前用户: {row[2]}")
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ psycopg2 连接失败: {e}")
        return False


async def test_asyncpg():
    """测试 asyncpg 异步连接"""
    print("\n" + "=" * 50)
    print("2. 测试 asyncpg (异步连接)")
    print("=" * 50)
    try:
        conn = await asyncpg.connect(
            host=PG_HOST,
            port=PG_PORT,
            user=PG_USER,
            password=PG_PASSWORD,
            database=PG_DATABASE,
            timeout=5
        )
        result = await conn.fetchrow("SELECT version(), current_database(), current_user")
        print(f"✅ asyncpg 连接成功!")
        print(f"   PostgreSQL 版本: {str(result[0])[:50]}...")
        print(f"   当前数据库: {result[1]}")
        print(f"   当前用户: {result[2]}")
        await conn.close()
        return True
    except Exception as e:
        print(f"❌ asyncpg 连接失败: {e}")
        return False


async def test_sqlalchemy():
    """测试 SQLAlchemy 异步连接"""
    print("\n" + "=" * 50)
    print("3. 测试 SQLAlchemy (异步引擎)")
    print("=" * 50)

    # 构建连接字符串
    # 注意：如果密码中有特殊字符，需要 URL 编码
    import urllib.parse
    encoded_password = urllib.parse.quote(PG_PASSWORD, safe='')

    database_url = f"postgresql+asyncpg://{PG_USER}:{encoded_password}@{PG_HOST}:{PG_PORT}/{PG_DATABASE}"
    print(f"   连接字符串: postgresql+asyncpg://{PG_USER}:***@{PG_HOST}:{PG_PORT}/{PG_DATABASE}")

    try:
        engine = create_async_engine(database_url, echo=False)
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT version(), current_database(), current_user"))
            row = result.fetchone()
            print(f"✅ SQLAlchemy 连接成功!")
            print(f"   PostgreSQL 版本: {str(row[0])[:50]}...")
            print(f"   当前数据库: {row[1]}")
            print(f"   当前用户: {row[2]}")
        await engine.dispose()
        return True
    except Exception as e:
        print(f"❌ SQLAlchemy 连接失败: {e}")
        return False


def test_pg_is_running():
    """测试 PostgreSQL 服务是否运行"""
    print("\n" + "=" * 50)
    print("0. 检查 PostgreSQL 服务状态")
    print("=" * 50)
    import subprocess
    try:
        result = subprocess.run(
            ['sc', 'query', 'postgresql-x64-18'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if "RUNNING" in result.stdout:
            print("✅ PostgreSQL 服务正在运行")
            return True
        else:
            print("⚠️ PostgreSQL 服务状态未知")
            return None
    except:
        print("⚠️ 无法查询服务状态")
        return None


async def main():
    print("\n" + "🔍 PostgreSQL 连接诊断工具".center(60, "="))
    print(f"   主机: {PG_HOST}:{PG_PORT}")
    print(f"   用户: {PG_USER}")
    print(f"   密码: {'*' * len(PG_PASSWORD)}")
    print(f"   数据库: {PG_DATABASE}")

    # 检查服务
    test_pg_is_running()

    # 测试各种连接方式
    results = []

    # 同步测试
    results.append(("psycopg2", test_psycopg2()))

    # 异步测试
    results.append(("asyncpg", await test_asyncpg()))
    results.append(("SQLAlchemy", await test_sqlalchemy()))

    # 汇总结果
    print("\n" + "=" * 50)
    print("📊 测试结果汇总")
    print("=" * 50)
    for name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   {name}: {status}")

    all_passed = all(r[1] for r in results)
    if all_passed:
        print("\n🎉 所有测试通过！问题可能在其他地方。")
    else:
        print("\n⚠️ 部分测试失败，请检查:")
        print("   1. PostgreSQL 密码是否正确")
        print("   2. 数据库是否存在")
        print("   3. pg_hba.conf 是否允许连接")
        print("   4. 防火墙是否开放端口")


if __name__ == "__main__":
    asyncio.run(main())