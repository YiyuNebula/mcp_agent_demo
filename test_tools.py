from tools.base_tool import read_local_file, get_city_weather

# 先手动新建 test.txt，随便写一行文字用于测试
print("=====文件读取测试=====")
print(read_local_file("test.txt"))
print("\n=====天气查询测试=====")
print(get_city_weather("北京"))