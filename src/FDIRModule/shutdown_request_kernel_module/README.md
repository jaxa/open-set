## shutdown_requestカーネルモジュール
- このモジュールはBUS-OBCに対してOBCの異常を知らせてシャットダウンを通知するためのカーネルモジュールであり、起動時にプロセスとして起動される。

## ビルド手順
- 作業ディレクトリは `/opt/open-set/FDIRModeule/shutdown_request_kernel_module` とする。

- build-depのためソースパッケージを有効化を行う
`sudo sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources`
`sudo apt update`

- カーネルビルドに必要なパッケージをインストール
`sudo apt build-dep –y linux`
`cp /boot/config-$(uname –r)  ./`

- コンパイル
`make`

## インストール手順

- インストール（depmod -A まで実行される）
`sudo make install`

- 再起動後も自動登録するため、以下を編集する。
`sudo vi /etc/modules-load.d/shutdown_request.conf`
  - 「shutdown_request」と記載する

- /proc/shutdown_requestにカーネルモジュールが登録される。以降、再起動後も自動登録される。
`sudo systemctl restart systemd-modules-load.service`


## インストール成功しているか確認する手順
### Read
`sudo cat /proc/shutdown_request`
  - 起動時点では、ノーマルモードとして「shutdown_request = 0」が記載される。

### Write
`sudo sh –c “/usr/bin/echo XXX > /proc/shutdown_request`
  - XXXには 0-255 の整数を入力すること。

### Debug メッセージ 
shutdown_request.c の printk(KERN_INFO ***) 文の出力が確認できる。
`sudo dmesg | grep shutdown_request`

