import pytest
import allure
import yaml
import os
import json
from common.readyaml import get_testcase_yaml
from common.recordlog import logs
from base.apiutil import RequestsBase
from common.debugtalk import DebugTalk

# 仅定义extract.yaml路径（一行搞定）
EXTRACT_YAML = "./extract.yaml"


@allure.feature('物料项目')
class TestProductModule:

    @allure.story('获取物料信息')
    @pytest.mark.run(order=2)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/getMaterial.yaml"))
    def test_getMaterial(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @allure.story('货主（托运人）下单')
    @pytest.mark.run(order=3)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/xiadan.yaml"))
    def test_xiadan(self, testcase):
        # 1. 读extract.yaml拿materialId第一个值（核心3行）
        with open(EXTRACT_YAML, "r", encoding="utf-8") as f:
            material_id = yaml.safe_load(f)["materialId"][0]  # 直接取第一个值
        testcase_str = str(testcase).replace("${get_extract_data(materialId,0)}", material_id)
        import ast
        testcase = ast.literal_eval(testcase_str)
        RequestsBase().specification_yaml(testcase)

    @allure.story('集团接收订单')
    @pytest.mark.run(order=4)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/jiedan.yaml"))
    def test_jiedan(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @allure.story('集团分配物流公司')
    @pytest.mark.run(order=5)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/fenpei.yaml"))
    def test_fenpei(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @allure.story('物流公司接单')
    @pytest.mark.run(order=6)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/wuliujiedan.yaml"))
    def test_wuliujiedan(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @allure.story('物流公司拆分订单')
    @pytest.mark.run(order=7)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/chaifendingdan.yaml"))
    def test_chaifendingdan(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('物流公司调度派车')
    @pytest.mark.run(order=8)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/paiche.yaml"))
    def test_paiche(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('获取调度单页面列表数据')
    @pytest.mark.run(order=9)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/diaodudanList.yaml"))
    def test_diaodudanList(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('获取调度单详情')
    @pytest.mark.run(order=10)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/diaodudan.yaml"))
    def test_diaodudan(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('司机APP端确认运输')
    @pytest.mark.run(order=11)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/driver.yaml"))
    def test_driver(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('SRM系统推送运量出库信息')
    @pytest.mark.run(order=12)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/SRM.yaml"))
    def test_SRM(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('计量系统推送入库、退货量')
    @pytest.mark.run(order=13)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/in_or_out.yaml"))
    def test_in_or_out(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('创建应付对账单')
    @pytest.mark.run(order=15)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/bill.yaml"))
    def test_bill(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('获取应付对账单详情及运费')
    @pytest.mark.run(order=16)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/payCost.yaml"))
    def test_payCost(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('添加承运商')
    @pytest.mark.run(order=17)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/add.yaml"))
    def test_add(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @allure.story('获取承运商列表')
    @pytest.mark.run(order=18)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/cysList.yaml"))
    def test_cysList(self, testcase):
        RequestsBase().specification_yaml(testcase)

    @pytest.mark.skip
    @allure.story('删除承运商')
    @pytest.mark.run(order=19)
    @pytest.mark.parametrize('testcase', get_testcase_yaml("./testcase/logistic/delete.yaml"))
    def test_delete(self, testcase):
        RequestsBase().specification_yaml(testcase)