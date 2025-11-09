"""
数据存储模块
负责保存和导出产品数据
"""
import json
import csv
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd
from loguru import logger
from config.config import Config


class DataStorage:
    """数据存储器"""
    
    def __init__(self):
        """初始化数据存储器"""
        self.config = Config
        self.data_dir = self.config.get_data_dir()
        
    def save_to_json(self, data: List[Dict], filename: Optional[str] = None) -> Path:
        """
        保存数据为JSON格式
        
        Args:
            data: 要保存的产品数据列表
            filename: 文件名，如果不提供则自动生成
            
        Returns:
            Path: 保存的文件路径
        """
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"products_{timestamp}.json"
            
            filepath = self.data_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.success(f"数据已保存为JSON: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"保存JSON文件时发生错误: {e}")
            raise
    
    def save_to_excel(self, data: List[Dict], filename: Optional[str] = None) -> Path:
        """
        保存数据为Excel格式
        
        Args:
            data: 要保存的产品数据列表
            filename: 文件名，如果不提供则自动生成
            
        Returns:
            Path: 保存的文件路径
        """
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"products_{timestamp}.xlsx"
            
            filepath = self.data_dir / filename
            
            # 转换为DataFrame
            df = pd.DataFrame(data)
            
            # 如果DataFrame为空，创建一个空的数据框
            if df.empty:
                logger.warning("数据为空，创建空的Excel文件")
                df = pd.DataFrame(columns=["product_name", "sales", "price", "month", "shop_name"])
            
            # 保存为Excel
            df.to_excel(filepath, index=False, engine='openpyxl')
            
            logger.success(f"数据已保存为Excel: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"保存Excel文件时发生错误: {e}")
            raise
    
    def save_to_csv(self, data: List[Dict], filename: Optional[str] = None) -> Path:
        """
        保存数据为CSV格式
        
        Args:
            data: 要保存的产品数据列表
            filename: 文件名，如果不提供则自动生成
            
        Returns:
            Path: 保存的文件路径
        """
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"products_{timestamp}.csv"
            
            filepath = self.data_dir / filename
            
            # 转换为DataFrame
            df = pd.DataFrame(data)
            
            # 如果DataFrame为空，创建一个空的数据框
            if df.empty:
                logger.warning("数据为空，创建空的CSV文件")
                df = pd.DataFrame(columns=["product_name", "sales", "price", "month", "shop_name"])
            
            # 保存为CSV
            df.to_csv(filepath, index=False, encoding='utf-8-sig')  # 使用utf-8-sig以支持Excel打开
            
            logger.success(f"数据已保存为CSV: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"保存CSV文件时发生错误: {e}")
            raise
    
    def save_to_database(self, data: List[Dict], table_name: str = "products") -> bool:
        """
        保存数据到数据库（可选功能）
        
        Args:
            data: 要保存的产品数据列表
            table_name: 表名
            
        Returns:
            bool: 保存成功返回True
        """
        try:
            # 这里可以实现数据库保存逻辑
            # 例如使用SQLite、PostgreSQL等
            logger.info(f"数据库保存功能待实现，数据将保存到表: {table_name}")
            logger.info(f"共 {len(data)} 条数据")
            return True
            
        except Exception as e:
            logger.error(f"保存到数据库时发生错误: {e}")
            return False
    
    def export_to_excel(self, data: List[Dict], filename: Optional[str] = None) -> Path:
        """
        导出数据为Excel（便捷方法）
        
        Args:
            data: 要保存的产品数据列表
            filename: 文件名
            
        Returns:
            Path: 保存的文件路径
        """
        return self.save_to_excel(data, filename)
    
    def export_to_csv(self, data: List[Dict], filename: Optional[str] = None) -> Path:
        """
        导出数据为CSV（便捷方法）
        
        Args:
            data: 要保存的产品数据列表
            filename: 文件名
            
        Returns:
            Path: 保存的文件路径
        """
        return self.save_to_csv(data, filename)
    
    def filter_data(self, data: List[Dict], min_sales: Optional[int] = None, 
                   max_sales: Optional[int] = None, month: Optional[str] = None) -> List[Dict]:
        """
        筛选数据（在保存前进行二次筛选）
        
        Args:
            data: 原始数据列表
            min_sales: 最小销量
            max_sales: 最大销量
            month: 目标月份
            
        Returns:
            List[Dict]: 筛选后的数据列表
        """
        filtered_data = data.copy()
        
        # 按销量筛选
        if min_sales is not None:
            filtered_data = [item for item in filtered_data 
                           if item.get('sales', 0) >= min_sales]
        
        if max_sales is not None:
            filtered_data = [item for item in filtered_data 
                           if item.get('sales', 0) <= max_sales]
        
        # 按月份筛选
        if month:
            filtered_data = [item for item in filtered_data 
                           if item.get('month', '') == month]
        
        logger.info(f"筛选前: {len(data)} 条，筛选后: {len(filtered_data)} 条")
        return filtered_data

