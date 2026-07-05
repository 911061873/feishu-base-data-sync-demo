import { useEffect, useState } from 'react';
import { bitable } from '@lark-base-open/connector-api';
import { Alert, Button, Form, Input, Typography } from 'antd';
import './App.css';

interface ConfigForm {
  'config-item-1': string;
  'config-item-2': string;
}

export default function App() {
  const [form] = Form.useForm<ConfigForm>();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [environment, setEnvironment] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadConfig() {
      try {
        const [config, userId, tenantKey] = await Promise.all([
          bitable.getConfig(),
          bitable.getUserId(),
          bitable.getTenantKey(),
        ]);

        form.setFieldsValue({
          'config-item-1': String(config['config-item-1'] ?? ''),
          'config-item-2': String(config['config-item-2'] ?? ''),
        });
        setEnvironment(`用户：${userId} · 租户：${tenantKey}`);
      } catch (cause) {
        console.error(cause);
        setError('未检测到飞书连接器环境，可预览页面但无法读取或保存配置。');
      } finally {
        setLoading(false);
      }
    }

    void loadConfig();
  }, [form]);

  async function handleSaveConfig(config: ConfigForm) {
    setSaving(true);
    setError('');
    try {
      await bitable.saveConfigAndGoNext(config);
    } catch (cause) {
      console.error(cause);
      setError(cause instanceof Error ? `保存失败：${cause.message}` : '保存失败，请稍后重试。');
      setSaving(false);
    }
  }

  return (
    <main>
      <Typography.Title level={4}>数据同步配置</Typography.Title>
      {error && <Alert message={error} type="warning" showIcon />}

      <Form<ConfigForm>
        form={form}
        layout="vertical"
        disabled={loading}
        onFinish={handleSaveConfig}
        autoComplete="off"
      >
        <Form.Item label="配置项-1" name="config-item-1">
          <Input placeholder="请输入配置内容" />
        </Form.Item>
        <Form.Item label="配置项-2" name="config-item-2">
          <Input placeholder="请输入配置内容" />
        </Form.Item>
        <Button type="primary" htmlType="submit" loading={saving} block>
          下一步
        </Button>
      </Form>

      {environment && <Typography.Text type="secondary">{environment}</Typography.Text>}
    </main>
  );
}
