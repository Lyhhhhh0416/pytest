import json
import os
import yaml
from conf.setting import FILE_PATH

def get_testcase_yaml(file):
    '''
    获取yaml文件的数据
    :param file: yaml文件的路径
    :return: 返回读取到的yaml文件
    '''

    try:
        with open(file, 'r', encoding='utf-8') as f:
            yaml_data = yaml.safe_load(f)  # 安全读取
            return yaml_data
    except Exception as e:
        print(e)

class ReadYamlDate:
    '''读取yaml数据，以及写入数据到yaml文件'''
    def __init__(self, yaml_file=None):
        if yaml_file is not None:
            self.yaml_file = yaml_file
        else:
            self.yaml_file = '../testcase/Login/login.yaml'

    def write_yaml_data(self, value):
        '''
        写入数据到yaml文件
        :param value: (dirt)写入的数据
        :return:
        '''
        file = None
        try:
            file_path = FILE_PATH['extract']
            if isinstance(value, dict):
                with open(file_path, mode='a', encoding='utf-8') as file:  # a模式：以追加的形式  w模式：清掉原来的，重新写入
                    write_data = yaml.dump(value, allow_unicode=True, sort_keys=False)  # 向yaml文件写入数据
                    file.write(write_data)
            else:
                print("写入到[extract.yaml]的数据必须为字典类型！")
        except Exception as e:
            print(e)
        finally:
            file.close()



    def get_extract_yaml(self, node_name):
        """
        读取接口提取的变量值
        :param node_name: yaml文件的key值
        :return: 对应key的value，异常/不存在返回None
        """
        # 1. 基于FILE_PATH统一路径，转为绝对路径（核心修复路径问题）
        file_path = FILE_PATH['extract']
        abs_file_path = os.path.abspath(file_path)  # 消除相对路径歧义

        # 2. 检查文件是否存在，不存在则安全创建
        if not os.path.exists(abs_file_path):
            print("extract.yaml不存在")
            # 确保上级目录存在（避免创建文件时目录不存在报错）
            os.makedirs(os.path.dirname(abs_file_path), exist_ok=True)
            # 安全创建文件并写入空yaml字典（避免读取空文件报错）
            with open(abs_file_path, 'w', encoding='utf-8') as f:
                f.write("{}")
            print("extract.yaml创建成功")

        # 3. 读取文件（用绝对路径，增加异常处理）
        try:
            with open(abs_file_path, 'r', encoding='utf-8') as rf:
                extract_data = yaml.safe_load(rf) or {}  # 空文件返回空字典
                return extract_data.get(node_name)  # 避免KeyError
        except Exception as e:
            print(f"读取extract.yaml失败：{e}")
            return None

    def clear_yaml_date(self):
        '''
        清空extract.yaml文件的数据
        :return:
        '''
        with open(FILE_PATH['extract'],'w') as f:
            f.truncate()

if __name__ == '__main__':
    res = get_testcase_yaml('../testcase/Login/login.yaml')[0]
    url = res['baseInfo']['url']
    new_url = 'http://127.0.0.1:8787' + url
    method = res['baseInfo']['method']
    data = res['testCase'][0]['data']
    from sendRequests import SendRequests

    send = SendRequests()
    res = send.run_main(method=method, url=new_url, data=data, header=None)
    print(res)
    # print(type(res))


    read = ReadYamlDate()
    res2 = read.get_extract_yaml('Token')
    print(res2)

    # python常用的数据类型：str list dict set tuple
    # json序列化(字典转字符串)反序列化(字符串转字典)
    json_str = json.dumps(res, ensure_ascii=False)
    # print(json_str)
    # print(type(json_str))

    # json反序列化(字符串转字典)
    json_dict = json.loads(json_str)
    # print(json_dict)
    # print(type(json_dict))