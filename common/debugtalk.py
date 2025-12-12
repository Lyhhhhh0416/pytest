import hashlib
import random

from common.readyaml import ReadYamlDate


class DebugTalk:

    def __init__(self):
        self.read = ReadYamlDate()

    def get_extract_order_data(self, data, randoms):
        '''
        获取extract.yaml数据，不为0,-1,-2的情况，就按顺序去读取key里面的数据
        :param data:
        :param randoms:
        :return:
        '''
        if randoms not in [0, -1, -2]:
            return data[randoms - 1]

    def get_extract_order_data(self, data, randoms):  # 顺序读取
        if randoms not in [0, -1, -2]:
            return data[randoms - 1]

    def get_extract_data_list(self, node_name, randoms=None):
        '''
        获取extract.yaml文件的数据
        :param node_name: extract.yaml中的key值
        :param random: 随机读取extract.yaml中的数据
        :return:
        '''
        data = self.read.get_extract_yaml(node_name)  # 拿到yaml文件数据
        if randoms is not None:
            data_value = {
                randoms: self.get_extract_order_data(data, randoms),
                0: random.choice(data),
                -1: '.'.join(data),
                -2: ','.join(data).split(',')
            }
            data = data_value[randoms]
        return data

    def get_extract_data(self, node_name, sec_node_name=None):
        '''
        获取extract.yaml文件的数据
        :param node_name: extract.yaml中的key值
        :param sec_node_name: extract.yaml中的key值
        :return:
        '''
        data = self.read.get_extract_yaml(node_name)  # 拿到yaml文件数据

        return data

    def md5_params(self, params):
        enc_data = hashlib.md5()
        enc_data.update(params.encode(encoding="utf-8"))
        return enc_data.hexdigest()




if __name__ == '__main__':
    debug = DebugTalk()
    print(debug.get_extract_data('id', 1))
